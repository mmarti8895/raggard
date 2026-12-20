import { parentPort, workerData } from "node:worker_threads";
import { basename } from "node:path";
import { scan, readSelected, folderStamp } from "./agents/folder.mjs";
import { encoder, indexFile, searchFiles } from "./agents/sections.mjs";
import { digest } from "./agents/keywords.mjs";

const { roots, withdrawn, revision, build, files, query, temp } = workerData;
function snapshot() {
  const deadline = performance.now() + 8000;
  const metadata = [];
  const skipped = {};
  const texts = new Map();
  const labels = roots.map((root, i) => {
    const fileId = (path) => digest(JSON.stringify([i, path]));
    const input = scan(root, deadline, temp, (path) =>
      withdrawn.has(fileId(path)),
    );
    const included = [];
    for (const { reason } of input.skipped)
      skipped[reason] = (skipped[reason] ?? 0) + 1;
    for (const { path, text } of input.files) {
      const id = fileId(path);
      included.push({
        id,
        path,
        root: i,
        kind: root.kind,
        sha256: digest(text),
        bytes: Buffer.byteLength(text),
      });
      texts.set(id, text);
    }
    const version = root.commit ?? digest(JSON.stringify(included));
    for (const file of included) metadata.push({ ...file, version });
    return {
      name: i + 1 + ". " + basename(root.root),
      kind: root.kind,
      version,
    };
  });
  const next = digest(JSON.stringify([labels, metadata, skipped]));
  if (!revision)
    return { revision: next, roots: labels, files: metadata, skipped };
  if (next !== revision) throw Error("Source changed. Preview again.");
  const encode = encoder(workerData.retrieval);
  const sections = new Map();
  let remaining = workerData.remainingBytes;
  for (const id of build) {
    const indexed = indexFile(texts.get(id), encode);
    remaining -= Buffer.byteLength(JSON.stringify(indexed));
    if (remaining < 0) throw Error("Narrow the selection.");
    sections.set(id, indexed);
  }
  return { sections };
}

const deadline = performance.now() + 4000;
function search() {
  const stamps = new Map();
  const rows = searchFiles(
    files,
    query,
    (file) => {
      const root = roots[file.root];
      if (root.kind === "folder")
        stamps.set(file.id, folderStamp(root.root, file.path));
      return readSelected(root, file.path, deadline, temp);
    },
    workerData.paired,
    workerData.retrieval,
  );
  return rows.map((row) => ({ ...row, stamp: stamps.get(row.source_id) }));
}
parentPort.postMessage(query ? search() : snapshot());
