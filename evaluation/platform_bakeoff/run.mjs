import { readFileSync } from "node:fs";
import { cpus, totalmem, release } from "node:os";
import { report } from "./development.mjs";

const input = new URL("../../eval/manifests/development.json", import.meta.url);
const pin = "8ad57d44cdaadba3ef7ab432c5298fbeaafbe2d8b6b26e3b76409080a6bcd3aa";
const data = report(readFileSync(input, "utf8").replaceAll("\r\n", "\n"), pin);
const host = {
  node: process.version,
  os: process.platform,
  release: release(),
  logicalCPUs: cpus().length,
  memory: totalmem(),
};
console.log(JSON.stringify({ host, ...data }));
