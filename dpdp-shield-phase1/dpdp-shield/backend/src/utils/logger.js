// Allow-list logger: any field not listed here is dropped.
const ALLOWED = ['requestId', 'method', 'route', 'status', 'durationMs', 'code', 'port', 'errorName'];
function log(event, fields = {}) {
  const safe = Object.fromEntries(ALLOWED.filter((k) => k in fields).map((k) => [k, fields[k]]));
  process.stdout.write(`${JSON.stringify({ time: new Date().toISOString(), event, ...safe })}\n`);
}
module.exports = { log };
