const mongoose = require('mongoose');
const { loadConfig } = require('./config/env');
const { createApp } = require('./app');
const { log } = require('./utils/logger');

const config = loadConfig();
const checks = {
  // Transactions need a replica set, so a standalone server counts as down.
  database: async () => mongoose.connection.readyState === 1
    && Boolean((await mongoose.connection.db.admin().command({ hello: 1 })).setName),
  aiService: async () => (await fetch(`${config.aiServiceUrl}/health`, { signal: AbortSignal.timeout(2000) })).ok,
};

const server = createApp({ ...config, checks }).listen(config.port, () => log('listening', { port: config.port }));

async function connect() {
  try {
    await mongoose.connect(config.mongoUri, { serverSelectionTimeoutMS: 3000 });
  } catch (error) {
    log('database_unavailable', { errorName: error.name });
    setTimeout(connect, 5000);
  }
}
connect();

for (const signal of ['SIGINT', 'SIGTERM']) {
  process.once(signal, () => server.close(async () => { await mongoose.disconnect(); process.exit(0); }));
}
