function integer(env, name, fallback, max) {
  const value = Number(env[name] || fallback);
  if (!Number.isInteger(value) || value < 1 || value > max) throw new Error(`Invalid ${name}`);
  return value;
}

// Error messages name the variable and never include its value.
function loadConfig(env = process.env) {
  for (const name of ['MONGODB_URI', 'AI_SERVICE_URL']) {
    if (!env[name]) throw new Error(`Missing ${name}`);
  }
  const llmProvider = env.LLM_PROVIDER || 'mock';
  if (llmProvider !== 'mock') throw new Error('Invalid LLM_PROVIDER');
  return Object.freeze({
    port: integer(env, 'PORT', 4000, 65535),
    mongoUri: env.MONGODB_URI,
    aiServiceUrl: env.AI_SERVICE_URL,
    frontendOrigin: env.FRONTEND_ORIGIN || 'http://localhost:5173',
    llmProvider,
    tokenTtlHours: integer(env, 'TOKEN_TTL_HOURS', 24, 720),
  });
}
module.exports = { loadConfig };
