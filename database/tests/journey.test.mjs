import assert from "node:assert/strict";
import { test } from "node:test";
import { withDatabase } from "./session.mjs";

test("lab denies both readers before publication and reaps the cluster", async () => {
  await withDatabase(async (send) => {
    for (const principal of ["workspace", "agent"])
      assert.equal(
        await send(["read", principal, "Orchid", ["plan"], []]),
        null,
      );
  });
});
