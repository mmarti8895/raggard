import { createWorkspace } from "./connected.mjs";
import tty from "node:tty";

export function launch() {
  try {
    if (process.argv.length !== 3 || !tty.isatty(process.stdout.fd))
      throw Error();
    const { server, code } = createWorkspace(process.argv[2]);
    server.listen(0, "127.0.0.1", () => {
      process.stdout.write(
        "Raggard workspace at http://127.0.0.1:" + server.address().port + "\n",
      );
      process.stdout.write(
        "One-time pairing code (private, valid for 15 minutes): " + code + "\n",
      );
    });
  } catch {
    console.error(
      "Run node nexus/connect.mjs <approved-indexed-catalog> in a private terminal. Check the pinned index and exclude private or generated content.",
    );
    process.exitCode = 1;
  }
}
launch();
