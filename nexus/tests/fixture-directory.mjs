import { mkdtempSync, realpathSync } from "node:fs";
import { join } from "node:path";
import { tmpdir } from "node:os";

// Test grants intentionally start from canonical paths. Some Windows hosts
// expose %TEMP% using an 8.3 alias; production must still reject redirected
// or noncanonical grants. Negative tests construct their own aliases.
export function fixtureDirectory(prefix) {
  return mkdtempSync(join(realpathSync.native(tmpdir()), prefix));
}
