import { parentPort, workerData } from "node:worker_threads";
import { openCatalog } from "./agents/query.mjs";

const { path, grantDigest, query } = workerData;
const catalog = openCatalog(path);
if (catalog.grantDigest !== grantDigest) throw Error("Grant changed.");
parentPort.postMessage(catalog.query({ scope: "repository", query }).evidence);
