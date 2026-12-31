const { Router } = require('express');

function healthRouter(checks) {
  const router = Router();
  router.get('/health', (req, res) => res.json({ status: 'ok' }));
  router.get('/health/ready', async (req, res) => {
    const entries = await Promise.all(Object.entries(checks).map(async ([name, check]) => {
      try { return [name, (await check()) ? 'up' : 'down']; } catch { return [name, 'down']; }
    }));
    const ready = entries.every(([, state]) => state === 'up');
    res.status(ready ? 200 : 503).json({ status: ready ? 'ready' : 'degraded', checks: Object.fromEntries(entries) });
  });
  return router;
}
module.exports = { healthRouter };
