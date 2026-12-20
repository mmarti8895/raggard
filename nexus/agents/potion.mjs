import { hash } from "node:crypto";
import {
  existsSync,
  mkdirSync,
  readFileSync,
  lstatSync,
  writeFileSync,
} from "node:fs";
import { createRequire } from "node:module";
import { homedir } from "node:os";
import { join } from "node:path";

const revision = "bf8b056651a2c21b8d2565580b8569da283cab23";
const assets = {
  "model.safetensors": [
    30236760,
    "f65d0f325faadc1e121c319e2faa41170d3fa07d8c89abd48ca5358d9a223de2",
  ],
  "tokenizer.json": [
    683666,
    "e67e803f624fb4d67dea1c730d06e1067e1b14d830e2c2202569e3ef0f70bb50",
  ],
  "tokenizer_config.json": [
    1431,
    "6725995e3ab3039857ff5bd99178a7cdf42863abb04449e7bb31feb1f55fe567",
  ],
};
export function modelDirectory(root = process.env.LOCALAPPDATA) {
  return join(
    root || join(homedir(), ".cache"),
    "Raggard",
    "models",
    "potion-base-8M",
    revision,
  );
}

function verify(bytes, [size, digest]) {
  if (bytes.length !== size || hash("sha256", bytes) !== digest)
    throw Error("Model integrity check failed.");
  return bytes;
}
function local(path, spec) {
  const info = lstatSync(path);
  if (!info.isFile() || info.size !== spec[0])
    throw Error("Model integrity check failed.");
  return verify(readFileSync(path), spec);
}

export async function installModel(
  dir = modelDirectory(),
  manifest = assets,
  request = fetch,
) {
  mkdirSync(dir, { recursive: true, mode: 0o700 });
  for (const [name, spec] of Object.entries(manifest)) {
    const path = join(dir, name);
    if (existsSync(path)) {
      local(path, spec);
      continue;
    }
    const url =
      "https://huggingface.co/minishlab/potion-base-8M/resolve/" +
      revision +
      "/" +
      name;
    const response = await request(url, {
      signal: AbortSignal.timeout(120000),
    });
    if (!response.ok)
      throw Error("Model download failed, HTTP " + response.status);
    const bytes = Buffer.alloc(spec[0]);
    let offset = 0;
    for await (const chunk of response.body) {
      if (offset + chunk.length > bytes.length)
        throw Error("Oversized model download.");
      bytes.set(chunk, offset);
      offset += chunk.length;
    }
    writeFileSync(path, verify(bytes.subarray(0, offset), spec), {
      flag: "wx",
      mode: 0o600,
    });
  }
  return dir;
}

export const dimensions = 256;
export const potion = {
  id: "potion-base-8M/" + revision + "/wordpiece-0.2.0-mean-v1",
  load(dir = modelDirectory(), manifest = assets) {
    try {
      const { Tokenizer } = createRequire(import.meta.url)(
        "@huggingface/tokenizers",
      );
      const file = (name) => local(join(dir, name), manifest[name]);
      const bytes = file("model.safetensors");
      const tokenizer = new Tokenizer(
        JSON.parse(file("tokenizer.json")),
        JSON.parse(file("tokenizer_config.json")),
      );
      // The pinned safetensors file has one F32 little-endian matrix after its 88-byte header.
      const weights = new DataView(
        bytes.buffer,
        bytes.byteOffset + 88,
        bytes.length - 88,
      );
      return (text) => {
        const { ids } = tokenizer.encode(text.slice(0, 4096), {
          add_special_tokens: false,
        });
        const vector = new Float32Array(dimensions);
        for (const id of ids) {
          if (id < 5) continue;
          for (let i = 0; i < dimensions; i++)
            vector[i] += weights.getFloat32((id * dimensions + i) * 4, true);
        }
        const norm = Math.hypot(...vector);
        if (norm) for (let i = 0; i < dimensions; i++) vector[i] /= norm;
        return vector;
      };
    } catch {
      throw Error(
        "Local model unavailable. Run npm ci and node setup-model.mjs from nexus.",
      );
    }
  },
};
