const request = require('supertest');
const { createApp } = require('../src/app');
const { loadConfig } = require('../src/config/env');
const { log } = require('../src/utils/logger');

const up = async () => true;
const app = (checks = { database: up, aiService: up }) => createApp({ frontendOrigin: 'http://localhost:5173', checks });
const SEED = 'seeded.person@example.com';
let output;
beforeEach(() => {
  output = '';
  jest.spyOn(process.stdout, 'write').mockImplementation((text) => { output += text; return true; });
});
afterEach(() => jest.restoreAllMocks());

test('liveness and readiness', async () => {
  await request(app()).get('/api/v1/health').expect(200, { status: 'ok' });
  await request(app()).get('/api/v1/health/ready').expect(200);
});
test('readiness is 503 when a dependency fails, without leaking the reason', async () => {
  const fail = async () => { throw new Error(SEED); };
  const res = await request(app({ database: fail, aiService: up })).get('/api/v1/health/ready').expect(503);
  expect(res.body.checks).toEqual({ database: 'down', aiService: 'up' });
  expect(res.text).not.toContain(SEED);
});
test('bad JSON, oversized bodies and unknown URLs never echo input', async () => {
  const bad = await request(app()).post('/api/v1/x').type('json').send(`{"p": ${SEED}`).expect(400);
  const big = await request(app()).post('/api/v1/x').send({ p: SEED.repeat(2000) }).expect(413);
  const missing = await request(app()).get(`/api/v1/${SEED}`).expect(404);
  for (const text of [bad.text, big.text, missing.text, output]) expect(text).not.toContain('seeded.person');
});
test('logger drops fields outside the allow-list', () => {
  log('x', { prompt: SEED, status: 200 });
  expect(output).not.toContain(SEED);
});
test('CORS allows only the configured origin', async () => {
  const res = await request(app()).get('/api/v1/health').set('Origin', 'http://evil.example');
  expect(res.headers['access-control-allow-origin']).toBeUndefined();
});
test('config has a 24 hour default and rejects bad values', () => {
  const env = { MONGODB_URI: 'mongodb://x', AI_SERVICE_URL: 'http://y' };
  expect(loadConfig(env).tokenTtlHours).toBe(24);
  expect(() => loadConfig({ ...env, TOKEN_TTL_HOURS: '0' })).toThrow('TOKEN_TTL_HOURS');
  expect(() => loadConfig({})).toThrow('MONGODB_URI');
});
