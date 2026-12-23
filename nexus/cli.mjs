import { main, terminal } from "./cli-core.mjs";
import { check } from "./cli-check.mjs";
import { query, catalog, sources } from "./cli-search.mjs";
import { workspace } from "./cli-workspace.mjs";
import { doctor } from "./cli-tools.mjs";
import { setup, toolsMenu } from "./cli-setup.mjs";
import { once } from "node:events";

export const open = {
  name: "open",
  title: "Start the sample workspace and show its address",
  usage: "open",
  async run({ io }) {
    const { createServer } = await import("./server.mjs");
    const server = createServer();
    server.listen(0, "127.0.0.1");
    await once(server, "listening");
    io.print(
      "Raggard at http://127.0.0.1:" +
        server.address().port +
        "\nPress Ctrl+C to stop.",
    );
    return { server };
  },
};
export const commands = [
  open,
  workspace,
  query,
  catalog,
  check,
  {
    ...doctor,
    title: "Check this computer or set up local tools",
    choose: toolsMenu,
  },
  { ...setup, hidden: true },
  sources,
];

if (import.meta.main !== false)
  process.exitCode = await main(commands, process.argv.slice(2), terminal());
