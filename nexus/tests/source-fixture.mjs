import { mkdtempSync, mkdirSync, writeFileSync, rmSync } from "node:fs";
import { join } from "node:path";
import { tmpdir } from "node:os";
import { repository } from "./repository.mjs";

export function sourceFixture() {
  const dir = mkdtempSync(join(tmpdir(), "rg-sources-"));
  const repo = repository(dir);
  const blob = repo.git(
    ["hash-object", "-w", "--stdin"],
    "General release notes.",
  );
  repo.git(
    ["update-index", "--index-info"],
    Array.from(
      { length: 148 },
      (_, i) => "100644 " + blob + "\tguide/" + i + ".md\n",
    ).join(""),
  );
  repo.stage("z/README.md", "Release notes\nGitlast shipped on Monday.");
  const pin = repo.commit("export function archiveNotes() {}");
  const folder = join(dir, "notes");
  mkdirSync(join(folder, "nested"), { recursive: true });
  function put(name, text) {
    writeFileSync(join(folder, name), text);
  }
  put("a.md", "Original note.");
  put("b.md", "Deletebefore.");
  put("c.md", "Withdrawthis.");
  put("README.md", "Town hall minutes.");
  put("nested/README.md", "Archive notes.");
  put("nested/.gitignore", "hidden.md\n");
  put("nested/hidden.md", "Not for display.");
  put("tiny.txt", "binary\0content");
  put("private.md", "password = synthetic-example");
  put("z.txt", "Line of text.\n".repeat(1000) + "Folderlast is at the end.");
  const path = join(dir, "grant.json");
  const roots = [
    { kind: "git", root: repo.root, commit: pin.commit },
    { kind: "folder", root: folder },
  ];
  writeFileSync(path, JSON.stringify({ roots }));
  return {
    dir,
    path,
    folder,
    roots,
    put,
    cleanup: () => rmSync(dir, { recursive: true, force: true }),
  };
}
