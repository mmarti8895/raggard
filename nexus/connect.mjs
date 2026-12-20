import { createWorkspace } from "./connected.mjs";
import tty from "node:tty";

export function launch() {
  try {
    if (process.argv.length !== 3 || !tty.isatty(process.stdout.fd))
      throw Error();
    const { server, code } = createWorkspace(process.argv[2], {
      generatorPort: process.env.RAGGARD_LLAMA_PORT,
      retrieval: process.env.RAGGARD_RETRIEVAL,
    });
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
      "Run node nexus/connect.mjs <catalog-or-source-grant> in a private terminal. Check the approved roots, pinned commits, index and optional RAGGARD_LLAMA_PORT. Use lexical, vector or hybrid for RAGGARD_RETRIEVAL. Vector and hybrid need a source grant and the local embedding model.",
    );
    process.exitCode = 1;
  }
}
launch();
