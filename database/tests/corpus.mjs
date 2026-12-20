import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { digest } from "../../nexus/agents/keywords.mjs";
import { potion } from "../../nexus/agents/potion.mjs";
import { indexFile, searchFiles } from "../../nexus/agents/sections.mjs";

const manifest = readFileSync(
  new URL("../../eval/manifests/development.json", import.meta.url),
  "utf8",
).replaceAll("\r\n", "\n");
const pin = "8ad57d44cdaadba3ef7ab432c5298fbeaafbe2d8b6b26e3b76409080a6bcd3aa";
assert.equal(digest(manifest), pin);
const { sources, cases } = JSON.parse(manifest);
const encode = potion.load();
const files = new Map();
for (const [id, source] of Object.entries(sources)) {
  const sha256 = digest(source.text);
  const sections = indexFile(source.text, encode);
  assert.equal(sections.length, 1);
  files.set(id, {
    id,
    kind: source.kind,
    sha256,
    version: sha256,
    path: id + ".md",
    sections,
  });
  source.sha256 = sha256;
  source.vectors = Object.values(sections[0].vectors);
}
for (const item of cases) {
  const selection = item.allowed.map((id) => files.get(id));
  item.encoding = Array.from(encode(item.query));
  item.local = selection.length
    ? searchFiles(
        selection,
        item.query,
        (file) => sources[file.id].text,
        false,
        "vector",
      )
    : [];
}
console.log(JSON.stringify({ pin, model: potion.id, sources, cases }));
