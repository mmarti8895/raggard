import { fixtureDirectory } from "./fixture-directory.mjs";
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import { join, dirname } from "node:path";
import { withdraw } from "../cli-withdraw.mjs";
import { protect, checkPrivate } from "../cli-private.mjs";
import { digest } from "../agents/keywords.mjs";

function fixture(t, indexed = true) {
  const dir = fixtureDirectory("withdraw lab ");
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  protect(dir);
  const path = join(dir, "grant"),
    target = join(dir, "Retired A"),
    moved = join(target, "grant");
  const key = path + ".keywords",
    lock = path + ".withdraw-lock";
  const original = "synthetic";
  fs.writeFileSync(path, original, { mode: 0o600 });
  if (indexed) fs.writeFileSync(key, "snapshot", { mode: 0o600 });
  const info = fs.lstatSync(path, { bigint: true });
  const grant = {
    path,
    original,
    indexed,
    identity: [info.dev, info.ino, info.ctimeNs, info.size],
    deadline: Infinity,
    entries: [[]],
    config: { keywordIndex: digest("snapshot") },
  };
  const values = { catalog: path, "withdraw-to": target };
  const fast = { check() {}, secure() {} };
  const run = (confirm, io = {}, options = fast, reuse = indexed) =>
    withdraw(grant, { ...values, confirm }, io, reuse, options);
  const preview = async () => (await run()).data.review;
  return {
    dir,
    path,
    key,
    lock,
    target,
    moved,
    grant,
    values,
    run,
    preview,
    fast,
  };
}
const refused = { code: 3 },
  conflict = { code: 6 },
  partial = { code: 5, message: /^WITHDRAWN_NO_REUSE/ },
  uncertain = { code: 5, message: /^WITHDRAWN_UNVERIFIED/ };

test("a protected verified pair moves only on separate, matching approval", async (t) => {
  const { dir, path, key, lock, moved, values, run } = fixture(t);
  values.json = true;
  const { data } = await run(undefined, { interactive: true }, {});
  assert.match(data.review, /^[a-f0-9]{64}$/);
  assert.deepEqual(data, {
    v: 1,
    operation: "withdraw_preview",
    review: data.review,
    count: 1,
  });
  assert.equal(fs.readdirSync(dir).length, 2);
  const result = await run(data.review, {}, {});
  assert.deepEqual(result.data, {
    v: 1,
    operation: "withdraw",
    status: "withdrawn",
    reusable: true,
  });
  for (const file of [path, key, lock]) assert.ok(!fs.existsSync(file));
  assert.equal(fs.readFileSync(moved, "utf8"), "synthetic");
  assert.equal(fs.readFileSync(moved + ".keywords", "utf8"), "snapshot");
  assert.doesNotMatch(result.text, new RegExp(data.review));
});
test("interactive warning and decline leave the source unchanged; unindexed is never reusable", async (t) => {
  const { dir, run } = fixture(t, false);
  const io = {
    interactive: true,
    confirm(question) {
      for (const advice of [/agent/i, /private/i, /retai/i, /reviv/i])
        assert.match(question, advice);
      return false;
    },
  };
  assert.equal(await run(undefined, io), undefined);
  assert.deepEqual(fs.readdirSync(dir), ["grant"]);
  const result = await run(undefined, {
    interactive: true,
    confirm: () => true,
  });
  assert.equal(result.data.reusable, false);
});
test("reject invalid approval, changed bytes or identity, wrong targets, reservations and links", async (t) => {
  const { dir, path, key, lock, target, grant, values, run, preview } =
    fixture(t);
  const review = await preview();
  for (const confirm of ["BAD", ""])
    await assert.rejects(run(confirm), { code: 2 });
  await assert.rejects(run("0".repeat(64)), conflict);
  for (const bad of [
    join(dirname(dir), "elsewhere"),
    "//network",
    "../path",
    path + ".keywords",
    lock,
    "*.txt",
  ]) {
    values["withdraw-to"] = bad;
    await assert.rejects(run(review), { code: 2 });
  }
  values["withdraw-to"] = target + "other";
  await assert.rejects(run(review), conflict);
  values["withdraw-to"] = target;
  fs.mkdirSync(target);
  await assert.rejects(run(review), conflict);
  fs.rmdirSync(target);
  fs.mkdirSync(lock);
  await assert.rejects(run(review), conflict);
  fs.rmdirSync(lock);
  fs.linkSync(path, join(dir, "alias"));
  await assert.rejects(run(review), refused);
  fs.unlinkSync(join(dir, "alias"));
  fs.unlinkSync(key);
  await assert.rejects(run(review), conflict);
  grant.identity[1]++;
  await assert.rejects(run(review), conflict);
  assert.ok(fs.existsSync(path));
});
test("a changed companion invalidates confirmation; a fresh damaged preview retires only the active grant", async (t) => {
  const { path, key, run, preview } = fixture(t);
  const review = await preview();
  fs.writeFileSync(key, "wrong");
  await assert.rejects(run(review), conflict);
  const fresh = (await run(undefined, {}, { check() {} }, false)).data.review;
  await assert.rejects(
    run(fresh, {}, { check() {}, secure() {} }, false),
    partial,
  );
  assert.ok(!fs.existsSync(path));
  assert.equal(fs.readFileSync(key, "utf8"), "wrong");
});
test("missing companion is reported after retirement and never synthesized", async (t) => {
  const { path, key, run, fast } = fixture(t);
  fs.unlinkSync(key);
  const { data } = await run(undefined, {}, fast, false);
  await assert.rejects(run(data.review, {}, fast, false), partial);
  assert.ok(!fs.existsSync(path));
});
test("preflight uncertainty, denial after confirmation and expiration retain the active grant", async (t) => {
  const { dir, run, preview, grant } = fixture(t);
  const review = await preview();
  await assert.rejects(
    run(
      review,
      {},
      {
        check() {
          throw Error("private detail");
        },
      },
    ),
    refused,
  );
  await assert.rejects(
    run(
      review,
      {},
      {
        check() {},
        secure() {
          throw Error("interrupt");
        },
      },
    ),
    refused,
  );
  grant.deadline = 0;
  await assert.rejects(run(review), { code: 4 });
  assert.equal(fs.readdirSync(dir).length, 2);
});
test("post-move ACL uncertainty is never success or rollback", async (t) => {
  const { path, run, preview } = fixture(t);
  await assert.rejects(
    run(
      await preview(),
      {},
      {
        secure() {},
        check() {
          if (!fs.existsSync(path)) throw Error("changed");
        },
      },
    ),
    uncertain,
  );
  assert.ok(!fs.existsSync(path));
});
test("failed companion movement is partial and leaves the catalog retired", async (t) => {
  const { run, preview, path, key, moved, lock } = fixture(t);
  const rename = fs.renameSync;
  t.mock.method(fs, "renameSync", (from, to) => {
    if (from === key) throw Error("interrupt");
    rename(from, to);
  });
  await assert.rejects(run(await preview()), partial);
  assert.ok(
    fs.existsSync(key) &&
      fs.existsSync(moved) &&
      !fs.existsSync(path) &&
      !fs.existsSync(lock),
  );
});
test("a racing publication is reported and never modified", async (t) => {
  const { run, preview, path } = fixture(t);
  const rename = fs.renameSync;
  t.mock.method(fs, "renameSync", (from, to) => {
    rename(from, to);
    if (from === path) fs.writeFileSync(path, "publisher");
  });
  await assert.rejects(run(await preview()), conflict);
  assert.equal(fs.readFileSync(path, "utf8"), "publisher");
});
test("POSIX private storage requires ownership and owner-only access", (t) => {
  const { dir } = fixture(t);
  const fake = (uid, mode) => () => ({ uid, mode });
  checkPrivate([dir], { win: false, uid: () => 1, stat: fake(1, 0o700) });
  for (const stat of [fake(2, 0o700), fake(1, 0o750)])
    assert.throws(() =>
      checkPrivate([dir], { win: false, uid: () => 1, stat }),
    );
});

test("explicit private storage checks use bounded scripted inspection only on Windows", (t) => {
  const { dir, path } = fixture(t);
  const run = t.mock.fn();
  checkPrivate([dir, path], { win: true, run, system: dir, timeout: 17 });
  const [, args, opts] = run.mock.calls[0].arguments;
  assert.ok(!args.join(" ").includes(path));
  assert.equal(opts.env.RAGGARD_CHECK_FILES, [dir, path].join("\n"));
  assert.equal(opts.timeout, 17);
  checkPrivate([dir, path]);
  protect(dir, { win: false, mode: 0o700 });
  assert.throws(() => protect(dir, { win: false, mode: 0o755 }));
});
test("refuse an indirect directory before moving any files", async (t) => {
  const { path, dir, grant, run } = fixture(t);
  const real = dir + " moved";
  fs.renameSync(dir, real);
  try {
    fs.symlinkSync(real, dir, "junction");
    await assert.rejects(run(), refused);
    assert.equal(fs.readFileSync(path, "utf8"), grant.original);
  } finally {
    if (fs.existsSync(dir)) fs.unlinkSync(dir);
    fs.renameSync(real, dir);
  }
});
test("an acquired reservation is never stolen or removed following replacement", async (t) => {
  const { run, lock, path } = fixture(t);
  await assert.rejects(
    run(undefined, {
      interactive: true,
      confirm() {
        fs.mkdirSync(lock);
        return true;
      },
    }),
    conflict,
  );
  assert.ok(fs.existsSync(lock));
  fs.rmdirSync(lock);
  await assert.rejects(
    run(
      undefined,
      { interactive: true, confirm: () => true },
      {
        secure(file) {
          if (file === lock) {
            fs.renameSync(lock, lock + "x");
            fs.mkdirSync(lock);
          }
        },
        check() {},
      },
    ),
    conflict,
  );
  assert.ok(fs.existsSync(path) && fs.existsSync(lock));
});
test("after catalog move, uncertainty in reservation release leaves no false refusal or success", async (t) => {
  const { run, preview, lock, path } = fixture(t);
  const remove = fs.rmdirSync;
  t.mock.method(fs, "rmdirSync", (dir) => {
    if (dir === lock) throw Error("busy");
    remove(dir);
  });
  await assert.rejects(run(await preview()), uncertain);
  assert.ok(!fs.existsSync(path));
});
test("pre-move failures never publish a grant", async (t) => {
  const { run, key, path, preview, grant, moved } = fixture(t);
  const review = await preview();
  grant.original = "different";
  await assert.rejects(run(review), conflict);
  grant.original = "synthetic";
  await assert.rejects(
    run(
      review,
      {},
      {
        check(paths) {
          if (paths.length > 3) fs.writeFileSync(moved, "competing grant");
        },
        secure() {},
      },
    ),
    conflict,
  );
  assert.equal(fs.readFileSync(moved, "utf8"), "competing grant");
  assert.ok(fs.existsSync(path) && fs.existsSync(key));
});
test("companion changed during review blocks the entire operation", async (t) => {
  const { run, key, path } = fixture(t);
  await assert.rejects(
    run(undefined, {
      interactive: true,
      confirm() {
        fs.unlinkSync(key);
        return true;
      },
    }),
    conflict,
  );
  assert.ok(fs.existsSync(path));
});
test("pre-move creation denial never proceeds", async (t) => {
  const { run, path, preview } = fixture(t);
  t.mock.method(fs, "mkdirSync", () => {
    throw Error("denied");
  });
  await assert.rejects(run(await preview()), refused);
  assert.ok(fs.existsSync(path));
});
test("a replaced destination after the first move never receives the companion", async (t) => {
  const { target, run, path, preview, key } = fixture(t);
  const rename = fs.renameSync;
  t.mock.method(fs, "renameSync", (from, to) => {
    rename(from, to);
    if (from === path) {
      rename(target, target + "x");
      fs.mkdirSync(target);
    }
  });
  await assert.rejects(run(await preview()), uncertain);
  assert.ok(fs.existsSync(key));
  assert.deepEqual(fs.readdirSync(target), []);
});
test("if a publication appears during lock release, report the conflict and keep it", async (t) => {
  const { run, preview, lock, path } = fixture(t);
  const remove = fs.rmdirSync;
  t.mock.method(fs, "rmdirSync", (dir) => {
    remove(dir);
    if (dir === lock) fs.writeFileSync(path, "other");
  });
  await assert.rejects(run(await preview()), conflict);
  assert.equal(fs.readFileSync(path, "utf8"), "other");
});

test("a change under interactive approval cannot create a reservation or target in an unreviewed directory", async (t) => {
  const { run, dir } = fixture(t);
  const moved = dir + " saved";
  try {
    await assert.rejects(
      run(undefined, {
        interactive: true,
        confirm() {
          fs.renameSync(dir, moved);
          fs.mkdirSync(dir, { mode: 0o700 });
          return true;
        },
      }),
      conflict,
    );
    assert.deepEqual(fs.readdirSync(dir), []);
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
    fs.renameSync(moved, dir);
  }
});
test("the approved operator must still control the source before a reservation is attempted", async (t) => {
  const { run, dir } = fixture(t);
  let pending = false;
  await assert.rejects(
    run(
      undefined,
      {
        interactive: true,
        confirm() {
          pending = true;
          return true;
        },
      },
      {
        secure() {},
        check() {
          if (pending) throw Error("permissions changed");
        },
      },
    ),
    refused,
  );
  assert.deepEqual(fs.readdirSync(dir), ["grant", "grant.keywords"]);
});
test("refuse ambiguous Windows trailing aliases and reserved selector names", async (t) => {
  const { values, run, target } = fixture(t);
  for (const name of [target + ".", target + " ", target + "?", target + "*"]) {
    values["withdraw-to"] = name;
    await assert.rejects(run(), { code: 2 });
  }
});
