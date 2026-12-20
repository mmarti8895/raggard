import assert from "node:assert/strict";
import test from "node:test";
import { sourceFixture } from "./source-fixture.mjs";
import { checkAgents } from "./journey-agents.mjs";

test("each client requires the operator grant and a current database release", async (t) => {
  const fixture = sourceFixture();
  t.after(fixture.cleanup);
  fixture.put(
    "README.md",
    "Release notes\nOrchid ships on Friday.\nOrchid uses the blue train.",
  );
  let reads = 0;
  let revoked = false;
  async function release(input, evidence) {
    reads++;
    if (revoked && input.source_ids.includes("plan")) return null;
    return evidence.map((row) => row.text);
  }
  const first = await checkAgents(fixture, release, "lexical", false);
  assert.equal(first.evidence.length, 2);
  assert.equal(reads, 4);
  revoked = true;
  const narrowed = await checkAgents(fixture, release, "lexical", false, true);
  assert.equal(narrowed.evidence.length, 1);
  assert.equal(reads, 12);
  assert.deepEqual(
    await checkAgents(fixture, release, "lexical", true),
    narrowed,
  );
  assert.equal(reads, 16);
});
