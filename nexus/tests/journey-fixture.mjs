import assert from "node:assert/strict";
import { once } from "node:events";
import { existsSync } from "node:fs";
import { createWorkspace } from "../connected.mjs";
import { isolatedModel } from "./isolated-model.mjs";
import { sourceFixture } from "./source-fixture.mjs";

export async function withJourney(review) {
  if (process.argv.includes("--database")) {
    const { withDatabase } = await import("../../database/tests/session.mjs");
    const { journeyLab } = await import("./journey-lab.mjs");
    return withDatabase((send) => serve(review, journeyLab(send)));
  }
  return serve(review);
}

async function serve(review, lab) {
  const fixture = lab?.fixture ?? sourceFixture();
  let runtime, server;
  async function offline() {
    const current = runtime;
    runtime = undefined;
    await current?.close();
  }
  try {
    fixture.put(
      "README.md",
      "Release notes\nOrchid ships on Friday.\nOrchid uses the blue train.",
    );
    const retrieval = process.env.RAGGARD_RETRIEVAL;
    if (!lab) fixture.put("a.md", "Vehicle.");
    runtime = await isolatedModel();
    const workspace = createWorkspace(fixture.path, {
      generatorPort: runtime.port,
      run: lab?.run,
      retrieval,
    });
    server = workspace.server;
    server.listen(0, "127.0.0.1");
    await once(server, "listening", { signal: AbortSignal.timeout(5000) });
    await review({
      origin: "http://127.0.0.1:" + server.address().port,
      code: workspace.code,
      offline,
      runtime,
      pin: fixture.roots[0].commit,
      put: fixture.put,
      lab,
    });
  } finally {
    try {
      await Promise.all([
        offline(),
        new Promise((resolve) => (server ? server.close(resolve) : resolve())),
      ]);
      assert.ok(!server?.listening);
    } finally {
      fixture.cleanup();
      assert.equal(existsSync(fixture.dir), false);
    }
  }
}
