import { main, terminal } from "./cli-core.mjs";
import { createServer } from "./server.mjs";
import { once } from "node:events";

export const open = {
  name: "open",
  title: "Start the sample workspace and show its address",
  usage: "open",
  async run({ io }) {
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
export const commands = [open];

if (import.meta.main !== false)
  process.exitCode = await main(commands, process.argv.slice(2), terminal());
