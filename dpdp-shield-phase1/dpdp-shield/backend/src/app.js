const express = require('express');
const core = require('./middleware/core');
const { healthRouter } = require('./modules/health/health.routes');

function createApp({ frontendOrigin, checks }) {
  const app = express();
  app.disable('x-powered-by');
  app.use(core.requestContext, core.cors(frontendOrigin), express.json({ limit: '32kb' }));
  app.use('/api/v1', healthRouter(checks));
  app.use(core.notFound, core.errorHandler);
  return app;
}
module.exports = { createApp };
