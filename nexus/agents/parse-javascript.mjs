import { text } from "node:stream/consumers";
import { findSymbols } from "./javascript-symbols.mjs";

const request = JSON.parse(await text(process.stdin));
console.log(JSON.stringify(findSymbols(request)));
