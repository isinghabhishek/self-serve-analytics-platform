// Cube.js main configuration
// Full RBAC and pre-aggregation implementation is added in task 8.

const { FileRepository } = require("@cubejs-backend/server-core");

module.exports = {
  // ── Database connection ─────────────────────────────────────────────────
  // Default: DuckDB (file-based, zero-config for local dev).
  // Switch to PostgreSQL by setting CUBEJS_DB_TYPE=postgres and the
  // corresponding CUBEJS_DB_* variables in your .env file.
  dbType: process.env.CUBEJS_DB_TYPE || "duckdb",

  // ── JWT authentication ──────────────────────────────────────────────────
  // CUBE_API_SECRET must be set in the environment (validated at startup).
  apiSecret: process.env.CUBEJS_API_SECRET,

  // ── Schema repository ───────────────────────────────────────────────────
  schemaPath: "schema",

  // ── CORS ────────────────────────────────────────────────────────────────
  http: {
    cors: {
      origin: process.env.CUBEJS_CORS_ORIGIN || "*",
    },
  },

  // ── Security context / RBAC (stub — full implementation in task 8) ──────
  contextToAppId: ({ securityContext }) =>
    `CUBEJS_APP_${(securityContext && securityContext.role) || "public"}`,

  queryRewrite: (query, { securityContext }) => {
    // TODO (task 8): implement role-based query rewriting and audit logging.
    return query;
  },
};
