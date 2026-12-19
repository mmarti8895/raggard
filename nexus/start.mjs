import { createServer } from "./server.mjs";
const server = createServer();
server.listen(8766, "127.0.0.1", () =>
  console.log("Raggard Nexus at http://127.0.0.1:8766"),
);
