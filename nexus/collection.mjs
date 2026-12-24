import {
  limits,
  selectionSize,
  passageRows,
  keywordCounts,
} from "./engine.mjs";
import { redact, defaults, inspectName, InspectionError } from "./policy.mjs";
const utf8 = new TextEncoder();
const key = (s) => s.normalize("NFKC").toLowerCase();
export class FolderError extends Error {}
function requireSafe(
  ok,
  message = "Unsafe folder path or conflicting tree. Choose a reviewed export.",
) {
  if (!ok) throw new FolderError(message);
}
function component(raw) {
  const normalized = raw.normalize("NFKC");
  for (const part of [raw, normalized])
    requireSafe(
      part &&
        part.isWellFormed() &&
        !/[\p{Cc}\p{Bidi_Control}\\/:*?"<>|]|[. ]$|^(?:con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\.|$)/iu.test(
          part,
        ),
    );
  const id = key(raw);
  requireSafe(
    ![".git", ".gitmodules", ".gitignore"].includes(id),
    "Folder contains repository controls. Choose a curated export.",
  );
  if (/^(?:\.|venv$)/i.test(id.trim())) return "hidden";
  try {
    return inspectName(raw, { ...defaults, generated: false })
      ? "generated"
      : null;
  } catch (error) {
    if (error instanceof InspectionError) return "private";
    throw error;
  }
}
export function checkLabel(label, docs) {
  const id = key(label);
  requireSafe(
    !docs.some(
      (d) => key(d.name) === id || (d.group && key(d.group.label) === id),
    ),
    "Name already in use. Choose another name.",
  );
}
export function tree(files, name, docs) {
  requireSafe(
    files.length > 0 && files.length <= 2048,
    "Choose a folder with 1 to 2,048 files.",
  );
  const label = name.trim();
  requireSafe(
    label.length <= 120 && !component(label),
    "Use a safe folder name up to 120 characters.",
  );
  checkLabel(label, docs);
  const entries = [],
    paths = new Map();
  let root,
    bytes = 0,
    metadata = 0;
  for (const file of files) {
    const { webkitRelativePath: full, size } = file;
    requireSafe(
      full && full.length <= 1024 && utf8.encode(full).length <= 1024,
      "Folder path must fit 1,024 bytes.",
    );
    metadata += utf8.encode(full).length;
    requireSafe(
      metadata <= 131072,
      "Folder paths exceed 128 KiB. Choose a smaller export.",
    );
    bytes += size;
    requireSafe(
      Number.isSafeInteger(size) && size >= 0 && bytes <= 8388608,
      "Choose a folder up to 8 MiB including skips.",
    );
    const [top, ...parts] = full.split("/");
    root ??= top;
    requireSafe(
      top === root &&
        !component(top) &&
        parts.length &&
        parts.at(-1) === file.name,
    );
    let prefix = "",
      reason = null;
    for (const [i, part] of parts.entries()) {
      const excluded = component(part);
      reason ??= excluded;
      prefix += "/" + key(part);
      const prior = paths.get(prefix);
      const directory = i < parts.length - 1;
      requireSafe(
        !prior || (directory && prior.directory && prior.part === part),
      );
      paths.set(prefix, { directory, part });
    }
    const path = parts.join("/");
    const engineName = label + "/" + path;
    if (!reason) checkLabel(engineName, docs);
    entries.push({ file, path, name: engineName, reason });
  }
  return { root, label, entries };
}

function decode(data) {
  let text;
  const decoder = new TextDecoder("utf8", { fatal: true, ignoreBOM: true });
  try {
    text = decoder.decode(data);
  } catch (error) {
    if (!(error instanceof TypeError)) throw error;
    return "binary";
  }
  if (text.includes("\0")) return "binary";
  if (!text.trim()) return "empty";
  requireSafe(
    text.length <= 100000,
    "Shorten the file to fit 100,000 UTF-16 units.",
  );
  try {
    if (redact(text, true) !== text) return "private";
  } catch (error) {
    if (error instanceof InspectionError) return "private";
    throw error;
  }
  return { text };
}
const hex = (bytes) =>
  Array.from(bytes, (b) => b.toString(16).padStart(2, "0")).join("");
async function digest(io, data) {
  const hash = new Uint8Array(await io.hash(data));
  return hex(hash);
}
async function inspectChildren(entries, io, retain) {
  const children = [],
    skips = {};
  let done = 0,
    bytes = 0;
  for (const { file, path, name, reason } of entries) {
    let skip = reason;
    if (!skip && !/\.(txt|md)$/i.test(path)) skip = "unsupported";
    if (!skip) {
      requireSafe(
        file.size <= 400000,
        "Shorten each text file to 400,000 bytes or fewer.",
      );
      const data = await io.read(file);
      requireSafe(
        data.byteLength === file.size,
        "File size changed. Select folder again.",
      );
      const value = decode(data);
      if (typeof value === "string") skip = value;
      else {
        bytes += file.size;
        children.push({
          name,
          path,
          ...retain(file, name, value.text, children.length),
          size: file.size,
          digest: await digest(io, data),
        });
      }
    }
    if (skip) skips[skip] = (skips[skip] ?? 0) + 1;
    io.progress(++done);
  }
  children.sort((a, b) =>
    hex(utf8.encode(a.path)) < hex(utf8.encode(b.path)) ? -1 : 1,
  );
  return { children, skips, bytes };
}

export function inspectFolder({ entries }, io) {
  return inspectChildren(entries, io, (file, name, text) => {
    let passages = 0;
    for (const row of passageRows(name, text)) passages++;
    return { file, units: text.length, passages };
  });
}

export function folderRevision(children, io) {
  return digest(
    io,
    utf8.encode(
      JSON.stringify([
        "folder-v1",
        children.map((c) => [c.path, c.size, c.digest]),
      ]),
    ),
  );
}

export async function scan({ root, label, entries }, io, stored = 0, used = 0) {
  let units = 0;
  const { children, skips, bytes } = await inspectChildren(
    entries,
    io,
    (_file, _name, text, count) => {
      units += text.length;
      requireSafe(
        used + units <= limits.characters,
        "Folder exceeds 100,000 UTF-16 units. Choose fewer files.",
      );
      slots(stored + count + 1);
      return { text };
    },
  );
  const revision = await folderRevision(children, io);
  return { root, label, children, skips, revision, bytes, units };
}

export function slots(count) {
  requireSafe(
    count <= limits.documents,
    "Only 20 document slots. Remove a source or choose fewer files.",
  );
  return limits.documents - count;
}
export const storedUnits = (docs) =>
  docs.reduce((n, d) => n + d.text.length, 0);
export function projectFolder(children, docs, enabled, reserved) {
  let units = storedUnits(docs),
    group = 0,
    bytes = 0;
  for (const child of children) {
    units += child.units;
    group += child.passages;
    bytes += child.size;
  }
  return {
    slots: limits.documents - docs.length - reserved - children.length,
    group,
    passages: (docs.length ? selectionSize(docs) : 0) + (enabled ? group : 0),
    units,
    active:
      docs.filter((d) => d.enabled).length + (enabled ? children.length : 0),
    bytes,
  };
}
export function capacity(children, docs, enabled, reserved) {
  requireSafe(
    children.length,
    "No eligible text files. Choose another folder.",
  );
  const remaining = slots(docs.length + children.length + reserved);

  const all = [...docs, ...children.map((c) => ({ ...c, enabled }))];
  requireSafe(
    storedUnits(all) <= limits.characters,
    "Remove sources to fit 100,000 UTF-16 units.",
  );
  try {
    const group = selectionSize(children.map((c) => ({ ...c, enabled: true })));
    return {
      slots: remaining,
      group,
      passages: selectionSize(all),
      units: storedUnits(all),
      active: all.filter((d) => d.enabled).length,
    };
  } catch {
    throw new FolderError(
      "Keep each folder and the active selection within 1,000 passages. Choose fewer files or deselect other sources.",
    );
  }
}

export function compare(children, previous) {
  const kept = new Map();
  let changed = 0,
    added = 0;
  for (const c of children) {
    const old = previous.get(c.path);
    if (!old) added++;
    else if (old.digest === c.digest) kept.set(c.path, old.counts);
    else changed++;
  }
  const removed = previous.size - changed - kept.size;
  previous.clear();
  return {
    kept,
    summary: `${added} added · ${changed} changed · ${removed} removed · ${kept.size} unchanged`,
  };
}
export async function build(
  children,
  group,
  step,
  kept = new Map(),
  enabled = true,
) {
  const indexed = [];
  let batch = 0;
  for (const child of children) {
    const counts = kept.get(child.path) ?? new Map();
    if (!kept.has(child.path))
      for (const row of passageRows(child.name, child.text)) {
        counts.set(row.start, keywordCounts(row.text));
        if (++batch % 32 === 0) await step(indexed.length);
      }
    indexed.push({ ...child, counts, enabled, group });
    await step(indexed.length);
  }
  return indexed;
}
export function sources(docs) {
  const seen = new Set(),
    list = [];
  docs.forEach((d, i) => {
    if (!d.group) list.push({ ...d, i });
    else if (!seen.has(d.group)) {
      seen.add(d.group);
      list.push({ i, name: d.group.label, group: d.group, enabled: d.enabled });
    }
  });
  return list;
}
export function citation(child, row) {
  const before = child.text.slice(0, row.start);
  const start = utf8.encode(before).length;
  const end = start + utf8.encode(row.text).length;
  const slice = utf8.encode(child.text).subarray(start, end);
  requireSafe(
    new TextDecoder().decode(slice) === row.text,
    "Evidence changed. Select folder again.",
  );
  return { line: before.split("\n").length, start, end };
}
