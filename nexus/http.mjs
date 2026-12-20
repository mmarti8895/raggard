import { createQueryServer } from "./agents/http.mjs";
import { openCatalog } from "./agents/query.mjs";

const [, , catalog, port = "8767"] = process.argv;
const { query } = openCatalog(catalog, {
  semantic: process.env.RAGGARD_AGENT_SEMANTIC === "1",
});
const server = createQueryServer(query, process.env.NEXUS_EVAL_TOKEN);
server.listen(Number(port), "127.0.0.1", () => {
  console.log(`http://127.0.0.1:${server.address().port}/eval/v1/query`);
});
