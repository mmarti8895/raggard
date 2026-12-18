import { createQueryServer } from "./agents/http.mjs";
import { openCatalog } from "./agents/query.mjs";

const [, , catalog, port = "8767"] = process.argv;
const { query } = openCatalog(catalog);
const server = createQueryServer(query, process.env.NEXUS_EVAL_TOKEN);
server.listen(Number(port), "127.0.0.1", () => {
  console.log(`http://127.0.0.1:${server.address().port}/eval/v1/query`);
});
