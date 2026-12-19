import { serveStdio } from "./agents/mcp.mjs";
import { openCatalog } from "./agents/query.mjs";

const { query, sourceIds, current, repository } = openCatalog(process.argv[2]);
await serveStdio(
  query,
  sourceIds,
  process.stdin,
  process.stdout,
  current,
  repository,
);
