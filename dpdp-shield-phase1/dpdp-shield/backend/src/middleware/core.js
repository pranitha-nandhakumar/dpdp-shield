const { randomUUID } = require('node:crypto');
const { log } = require('../utils/logger');

function requestContext(req, res, next) {
  req.id = `req_${randomUUID()}`;
  const started = Date.now();
  res.set({ 'X-Request-Id': req.id, 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff' });
  // Log the route pattern, never the raw URL, which could carry PII.
  res.on('finish', () => log('request', {
    requestId: req.id, method: req.method, route: req.route?.path || 'unmatched',
    status: res.statusCode, durationMs: Date.now() - started,
  }));
  next();
}

const cors = (origin) => (req, res, next) => {
  res.vary('Origin');
  if (req.headers.origin === origin) {
    res.set({
      'Access-Control-Allow-Origin': origin,
      'Access-Control-Allow-Credentials': 'true',
      'Access-Control-Allow-Headers': 'Authorization, Content-Type, X-API-Key',
      'Access-Control-Allow-Methods': 'GET, POST, DELETE',
      'Access-Control-Expose-Headers': 'X-Request-Id',
    });
  }
  return req.method === 'OPTIONS' ? res.sendStatus(204) : next();
};

function sendError(req, res, status, code, message) {
  res.status(status).json({ error: { code, message, requestId: req.id, details: [] } });
}

const notFound = (req, res) => sendError(req, res, 404, 'NOT_FOUND', 'Resource not found.');

// err.message is never logged or returned: parser errors can quote the request body.
function errorHandler(err, req, res, next) {
  if (res.headersSent) return next(err);
  const known = {
    'entity.parse.failed': [400, 'INVALID_JSON', 'Request body is not valid JSON.'],
    'entity.too.large': [413, 'PAYLOAD_TOO_LARGE', 'Request body is too large.'],
  }[err.type] || [500, 'INTERNAL_ERROR', 'Something went wrong.'];
  log('error', { requestId: req.id, code: known[1], errorName: err.name });
  return sendError(req, res, ...known);
}
module.exports = { requestContext, cors, notFound, errorHandler };
