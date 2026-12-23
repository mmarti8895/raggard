import fs from "node:fs";
import { basename, dirname, join, resolve } from "node:path";
import { validLocalPath } from "./agents/git.mjs";
import { digest, read, indexedLimits } from "./agents/keywords.mjs";
import { checkPrivate, protect } from "./cli-private.mjs";
import { CliError, invalid } from "./cli-core.mjs";

function conflict() {
  throw new CliError(
    6,
    "CONFLICT Review the current grant and destination again.",
  );
}
function refused() {
  throw new CliError(3, "REFUSED Catalog unavailable.");
}
function uncertain() {
  throw new CliError(
    5,
    "WITHDRAWN_UNVERIFIED Stop old readers. Reconcile the destination.",
  );
}
function budget(deadline) {
  const remaining = Math.floor(deadline - performance.now());
  if (remaining < 1) throw new CliError(4, "TIMEOUT Check state before retry.");
  return { timeout: Math.min(5000, remaining) };
}
function inspect(path) {
  return fs.lstatSync(path, { bigint: true, throwIfNoEntry: false });
}
function unused(path) {
  if (inspect(path)) conflict();
}
function directory(path) {
  const entry = inspect(path);
  if (!entry?.isDirectory() || fs.realpathSync.native(path) !== path) refused();
  return [entry.dev, entry.ino].join(":");
}
function stamp(path) {
  const entry = inspect(path);
  if (!entry) return null;
  if (!entry.isFile() || entry.nlink !== 1n) refused();
  return [entry.dev, entry.ino, entry.ctimeNs, entry.size].join(":");
}
function assertFile(path, identity, hash, maxBytes, moved = false) {
  const match = () => {
    const actual = stamp(path);
    if (
      !actual ||
      (moved
        ? actual.split(":").slice(0, 2).join(":") !==
          identity.split(":").slice(0, 2).join(":")
        : actual !== identity)
    )
      conflict();
  };
  match();
  if (digest(read(path, maxBytes)) !== hash) conflict();
  match();
}
function create(path) {
  try {
    fs.mkdirSync(path, { mode: 0o700 });
  } catch (error) {
    if (error.code === "EEXIST") conflict();
    throw error;
  }
  return directory(path);
}

function prepare(
  { path, identity, original, config, indexed, deadline },
  values,
  reusable,
  { check = checkPrivate, secure = protect },
) {
  const input = values["withdraw-to"];
  const parent = dirname(path),
    lock = path + ".withdraw-lock",
    key = path + ".keywords";
  if (
    [input, values.catalog].some(
      (value) =>
        !validLocalPath(value) ||
        /[*?]|[. ]$|(?:^|[\\/])\.\.(?:$|[\\/])/.test(value),
    )
  )
    invalid("Choose a literal local path.");
  const target = resolve(input);
  if (dirname(target) !== parent || [lock, key].includes(target))
    invalid("Choose a fresh sibling directory.");
  if (values.confirm !== undefined && !/^[a-f0-9]{64}$/.test(values.confirm))
    invalid("Check the withdrawal confirmation.");
  const sourceId = identity.join(":"),
    hash = digest(original);
  const parentId = directory(parent);
  const keyId = stamp(key);
  const review = digest(
    JSON.stringify([
      "withdraw",
      1,
      parentId,
      path,
      target,
      sourceId,
      hash,
      keyId,
      reusable,
    ]),
  );
  const moved = join(target, basename(path));
  const companion = moved + ".keywords";
  const source = (name, retired) =>
    assertFile(name, sourceId, hash, indexedLimits.catalogBytes, retired);
  const snapshot = (name, retired) =>
    assertFile(
      name,
      keyId,
      config.keywordIndex,
      indexedLimits.indexBytes,
      retired,
    );

  function verify(extra) {
    if (directory(parent) !== parentId || stamp(key) !== keyId) conflict();
    source(path, false);
    if (reusable) snapshot(key, false);
    check(
      [parent, path, ...(reusable ? [key] : []), ...extra],
      budget(deadline),
    );
  }
  verify([]);
  unused(target);
  unused(lock);
  if (values.confirm && values.confirm !== review) conflict();

  function apply() {
    let retired = false,
      paired = false;
    // A prompt can outlive both the permission check and the reviewed directory.
    if (!values.confirm) verify([]);
    budget(deadline);
    const lockId = create(lock);
    try {
      try {
        secure(lock, budget(deadline));
        const targetId = create(target);
        secure(target, budget(deadline));
        verify([lock, target]);
        if (
          directory(lock) !== lockId ||
          directory(target) !== targetId ||
          directory(parent) !== parentId ||
          stamp(key) !== keyId
        )
          conflict();
        source(path, false);
        unused(moved);
        unused(companion);
        budget(deadline);
        fs.renameSync(path, moved);
        retired = true;
        unused(path);
        if (reusable) {
          try {
            snapshot(key, false);
            if (directory(target) !== targetId) conflict();
            unused(companion);
            budget(deadline);
            fs.renameSync(key, companion);
            paired = true;
          } catch {
            // Verify the retired grant even if its companion was interrupted.
          }
        }
        check(
          [parent, target, moved, ...(paired ? [companion] : [])],
          budget(deadline),
        );
        if (directory(target) !== targetId || directory(parent) !== parentId)
          uncertain();
        source(moved, true);
        if (paired) snapshot(companion, true);
      } finally {
        if (directory(lock) !== lockId) conflict();
        fs.rmdirSync(lock);
      }
    } catch (error) {
      if (!retired) throw error;
      if (inspect(path)) conflict();
      uncertain();
    }
    unused(path);
    if (indexed && !paired)
      throw new CliError(
        5,
        "WITHDRAWN_NO_REUSE Grant withdrawn. Check retained files and rebuild cleanly.",
      );
    return {
      text: "Grant withdrawn. Stop old readers. Restoring the old path can revive them.",
      data: {
        v: 1,
        operation: "withdraw",
        status: "withdrawn",
        reusable: paired,
      },
    };
  }
  return { review, apply };
}

function guarded(action) {
  try {
    return action();
  } catch (error) {
    if (error instanceof CliError) throw error;
    refused();
  }
}

export async function withdraw(grant, values, io, reusable, options = {}) {
  const { review, apply } = guarded(() =>
    prepare(grant, values, reusable, options),
  );
  if (!values.confirm) {
    const count = grant.entries.length;
    const text =
      "Withdraw the selected agent grant (" +
      count +
      " sources)? Verification reads approved data. Stop old readers. Retain the copy privately. Restoring the old path can revive access.";
    if (values.json || !io.interactive)
      return {
        text: text + "\nReview: " + review,
        data: { v: 1, operation: "withdraw_preview", review, count },
      };
    if (!(await io.confirm(text))) return;
  }
  return guarded(apply);
}
