import assert from "node:assert/strict";
import { mkdtempSync, mkdirSync, writeFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { inspectSource } from "../policy.mjs";
import { lookup } from "../connected.mjs";
import { readSelected } from "../agents/folder.mjs";
import { digest } from "../agents/keywords.mjs";
import { potion } from "../agents/potion.mjs";
import { indexFile } from "../agents/sections.mjs";
import { repository } from "./repository.mjs";
import { checkAgents, questions } from "./journey-agents.mjs";

const paths = new Map([
  ["code", "z/README.md"],
  ["plan", "README.md"],
  ["vehicle", "a.md"],
]);
const key = (file) => [...paths].find(([, path]) => path === file.path)[0];

function labFixture() {
  const dir = mkdtempSync(join(tmpdir(), "rg-journey-"));
  const repo = repository(dir);
  repo.stage("z/README.md", "Release notes\nGitlast shipped on Monday.");
  const { commit } = repo.commit("password = synthetic-example");
  const folder = join(dir, "notes");
  mkdirSync(folder);
  const put = (name, text) => writeFileSync(join(folder, name), text);
  put("hidden.md", "Not for display.");
  put(".gitignore", "hidden.md\n");
  put("private.md", "fixture@example.invalid");
  const policy = { generated: true, personal: true };
  const safe = inspectSource(
    { name: "a.md", text: "Vehicle.\nContact fleet@example.invalid" },
    policy,
  );
  assert.equal(safe.text, "Vehicle.\nContact [email]");
  put(safe.name, safe.text);
  const roots = [
    { kind: "git", root: repo.root, commit },
    { kind: "folder", root: folder },
  ];
  const path = join(dir, "grant.json");
  writeFileSync(path, JSON.stringify({ roots }));
  return {
    dir,
    roots,
    path,
    put,
    cleanup: () => rmSync(dir, { recursive: true, force: true }),
  };
}

function hit(row, id) {
  const { line, start_byte, end_byte, text, source_sha256 } = row;
  return {
    source_id: id,
    path: paths.get(id),
    line,
    start_byte,
    end_byte,
    text,
    source_sha256,
  };
}

export function journeyLab(send) {
  const fixture = labFixture();
  let preview;
  async function run(data, signal) {
    const result = await lookup(data, signal);
    const deadline = performance.now() + 2000;
    function current(file) {
      const text = readSelected(
        data.roots[file.root],
        file.path,
        deadline,
        data.temp,
      );
      assert.equal(digest(text), file.sha256);
      return text;
    }
    if (!data.query) {
      if (!data.build) {
        assert.deepEqual(result.skipped, {
          "ignore rules": 1,
          ignored: 1,
          private: 2,
        });
        assert.deepEqual(result.files.map(key).sort(), [
          "code",
          "plan",
          "vehicle",
        ]);
        preview = result;
        return result;
      }
      assert.equal(preview.revision, data.revision);
      const encode = potion.load();
      const updates = preview.files
        .filter((f) => data.build.has(f.id))
        .map((file) => {
          const text = current(file);
          const [section] = indexFile(text, encode);
          return [key(file), file.path, text, Object.values(section.vectors)];
        });
      assert.equal(
        await send([updates.length === 3 ? "publish" : "refresh", ...updates]),
        true,
      );
      return result;
    }
    const selections = data.files.map(key);
    const selected = result.map((row) =>
      data.files.find((file) => file.id === row.source_id),
    );
    const hits = result.map((row, i) => hit(row, key(selected[i])));
    const approved = await send([
      "read",
      "workspace",
      data.query,
      selections,
      hits,
    ]);
    signal.throwIfAborted();
    assert.deepEqual(
      approved,
      hits.map((h) => h.text),
    );
    for (const file of selected) current(file);
    return result.map((row, i) => ({ ...row, text: approved[i] }));
  }
  const release = (input, rows) =>
    send([
      "read",
      "agent",
      input.query,
      input.source_ids,
      rows.map((row) => hit(row, row.source_id)),
    ]);
  const searched = [];
  async function search(page, origin, mode) {
    await page.fill("#query", questions[mode]);
    const pending = page.waitForResponse(origin + "/workspace/search");
    await page.press("#query", "Enter");
    const { evidence } = await (await pending).json();
    assert.equal(evidence.length, 2);
    for (const [i, item] of evidence.entries()) {
      const response = page.waitForResponse(origin + "/workspace/citation");
      await page.locator("#results article").nth(i).getByRole("button").click();
      const row = await (await response).json();
      assert.equal(row.id, item.id);
      searched.push(hit(row, key(row)));
      await page.click("#dismiss");
    }
  }
  async function parity(first, mode) {
    assert.equal(await send(["read", "agent", "Orchid", ["plan"], []]), null);
    assert.equal(await send(["agent"]), true);
    assert.equal(await send(["read", "agent", "Car", ["vehicle"], []]), null);
    const answer = await checkAgents(fixture, release, mode, false);
    assert.deepEqual(
      searched,
      answer.evidence.map((row) => hit(row, row.source_id)),
    );
    assert.deepEqual(
      answer.evidence.map((row) => hit(row, row.source_id)),
      first.map((row) => hit(row, key(row))),
    );
    console.log(
      mode,
      "paired browser, HTTP, MCP, Python and CLI evidence verified",
    );
  }
  async function withdrawWorkspace() {
    assert.equal(await send(["withdraw", "workspace"]), true);
  }
  async function withdrawAgent(mode) {
    await checkAgents(fixture, release, mode, false);
    assert.equal(await send(["withdraw", "agent"]), true);
    await checkAgents(fixture, release, mode, false, true);
    await checkAgents(fixture, release, mode, true);
    console.log(mode, "independent revocation verified");
  }
  return { fixture, run, search, parity, withdrawWorkspace, withdrawAgent };
}
