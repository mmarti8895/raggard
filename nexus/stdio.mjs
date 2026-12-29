import { serveStdio } from "./agents/mcp.mjs";
import { openCatalog } from "./agents/query.mjs";

const semantic = process.env.RAGGARD_AGENT_SEMANTIC === "1";
const {
  query,
  sourceIds,
  current,
  repository,
  contextSearch,
  contextRead,
  evidenceAvailable,
} = openCatalog(process.argv[2], {
  semantic,
});
await serveStdio(
  query,
  sourceIds,
  process.stdin,
  process.stdout,
  current,
  repository,
  semantic,
  process.env.RAGGARD_AGENT_EVIDENCE === "1"
    ? { contextSearch, contextRead, evidenceAvailable }
    : undefined,
);
