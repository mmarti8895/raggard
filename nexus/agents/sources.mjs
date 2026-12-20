import { lstatSync, realpathSync } from "node:fs";
import { basename, isAbsolute, relative, sep } from "node:path";
import { read, indexedLimits } from "./keywords.mjs";
import { validLocalPath } from "./git.mjs";
import { folderStamp } from "./folder.mjs";
import { defaults, inspectName } from "../policy.mjs";

const empty = () => ({
  revision: "",
  roots: [],
  files: [],
  skipped: {},
  indexed: 0,
  reused: 0,
  failed: 0,
});

function identify(root) {
  if (!validLocalPath(root) || !isAbsolute(root))
    throw Error("Use an absolute local root.");
  const info = lstatSync(root, { bigint: true });
  if (!info.isDirectory()) throw Error("Use a directory without links.");
  return [realpathSync.native(root), String(info.dev), String(info.ino)];
}

function checkRoots(config) {
  const { roots } = config;
  if (
    Object.keys(config).length !== 1 ||
    !Array.isArray(roots) ||
    roots.length < 1 ||
    roots.length > 2
  )
    throw Error("Select one or two roots.");
  return roots.map((item, i) => {
    const git = item.kind === "git";
    if (
      (!git && item.kind !== "folder") ||
      Object.keys(item).length !== (git ? 3 : 2) ||
      (git &&
        (typeof item.commit !== "string" ||
          !/^[a-f0-9]{40}(?:[a-f0-9]{24})?$/.test(item.commit)))
    )
      throw Error("Expected a folder or pinned checkout.");
    const [path] = identify(item.root);
    inspectName(basename(path), defaults);
    for (const other of roots.slice(0, i)) {
      const [earlier] = identify(other.root);
      for (const delta of [relative(path, earlier), relative(earlier, path)]) {
        if (
          !isAbsolute(delta) &&
          delta !== ".." &&
          !delta.startsWith(".." + sep)
        )
          throw Error("Select disjoint roots.");
      }
    }
    return { ...item, root: path };
  });
}

function describe(snapshot, active) {
  const { revision, roots, files, skipped, indexed, reused, failed } = snapshot;
  return {
    revision,
    active: active.revision,
    roots,
    skipped,
    indexed,
    reused,
    failed,
    bytes: files.reduce((total, file) => total + file.bytes, 0),
    queued: files.length - indexed - failed,
    files: files.map(({ id, root, path, bytes }) => ({
      id,
      root,
      path,
      bytes,
    })),
  };
}

export function sourceGrant(path, original, config) {
  const roots = checkRoots(config);
  const identities = JSON.stringify(config.roots.map((r) => identify(r.root)));
  const withdrawn = new Set();
  let active = empty();
  let pending;
  function current() {
    try {
      return (
        read(path, indexedLimits.catalogBytes) === original &&
        JSON.stringify(config.roots.map((r) => identify(r.root))) === identities
      );
    } catch {
      return false;
    }
  }
  function reset() {
    pending = undefined;
    active = empty();
    withdrawn.clear();
  }
  function progress() {
    return describe(pending ?? active, active);
  }
  function prune(keep) {
    const files = active.files.filter(keep);
    if (files.length === active.files.length) return;
    active = files.length
      ? {
          ...active,
          files,
          indexed: files.length,
          reused: 0,
          skipped: {
            ...active.skipped,
            removed:
              (active.skipped.removed ?? 0) +
              active.files.length -
              files.length,
          },
        }
      : empty();
  }
  function cancel() {
    pending = undefined;
    return progress();
  }
  function withdraw(id) {
    if (
      ![...active.files, ...(pending?.files ?? [])].some(
        (file) => file.id === id,
      )
    )
      throw Error("Unknown file.");
    withdrawn.add(id);
    prune((file) => file.id !== id);
    return cancel();
  }
  async function preview(run) {
    pending = undefined;
    const snapshot = await run({ roots, withdrawn });
    const hashes = new Map(snapshot.files.map((f) => [f.id, f.sha256]));
    prune((file) => hashes.get(file.id) === file.sha256);
    pending = { ...empty(), ...snapshot };
    return progress();
  }
  async function batch(revision, run) {
    const draft = pending;
    if (
      !draft ||
      draft.revision !== revision ||
      draft.failed ||
      !draft.files.length
    )
      throw Error("Preview again.");
    const { indexed, files } = draft;
    const slice = files.slice(indexed, indexed + indexedLimits.files);
    const previous = new Map(active.files.map((file) => [file.id, file]));
    const build = new Set(
      slice.filter((file) => !previous.has(file.id)).map((f) => f.id),
    );
    try {
      const remainingBytes =
        indexedLimits.indexBytes - Buffer.byteLength(JSON.stringify(files));
      const { sections } = await run({
        roots,
        withdrawn,
        revision,
        build,
        remainingBytes,
      });
      for (const file of slice) {
        file.sections = build.has(file.id)
          ? sections.get(file.id)
          : previous.get(file.id).sections;
      }
      if (Buffer.byteLength(JSON.stringify(files)) > indexedLimits.indexBytes)
        throw Error("Narrow the selection.");
      draft.indexed += slice.length;
      draft.reused += slice.length - build.size;
      if (draft.indexed === files.length) {
        active = draft;
        pending = undefined;
      }
      return progress();
    } catch (error) {
      for (const file of files) delete file.sections;
      draft.failed = files.length - indexed;
      throw error;
    }
  }
  async function search(query, run, ids) {
    const files = ids
      ? active.files.filter((file) => ids.includes(file.id))
      : active.files;
    if (!files.length || (ids && files.length !== ids.length))
      throw Error("No active revision.");
    const paired = ids?.length === 2;
    if (paired && files[0].kind === files[1].kind)
      throw Error("Select one Git file and one folder file.");
    const rows = await run({ roots, query, files, paired });
    for (const row of rows) {
      const file = active.files.find((f) => f.id === row.source_id);
      if (
        file.kind === "folder" &&
        row.stamp !== folderStamp(roots[file.root].root, file.path)
      )
        throw Error("Source changed.");
      row.rootLabel = active.roots[file.root].name;
    }
    return rows;
  }
  return { current, reset, progress, cancel, withdraw, preview, batch, search };
}
