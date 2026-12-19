import { limits } from "./engine.mjs";

export class InspectionError extends Error {}

export const defaults = Object.freeze({ generated: true, personal: true });

const privateFile =
  /(?:^|[\\/])(?:\.env|\.npmrc|\.netrc|\.pypirc|\.ssh|\.aws|\.git|id_(?:rsa|ed25519|ecdsa)|credentials?|secrets?|service[-_]account)(?:[.\\/]|$)|\.(?:pem|key|pfx|p12|jks)(?:\.|$)/i;
const generatedFile =
  /(?:^|[\\/])(?:dist|build|target|node_modules|vendor|coverage|__pycache__)(?:[\\/]|$)|\.(?:generated|min)\./i;
const credential =
  /\b(?:[\w-]{1,64}_)?(?:api[ _-]?key|(?:access[ _-]?|refresh[ _-]?)?token|password|passwd|secret|authorization)["']?[^\S\r\n]*[:=][^\r\n]*|\bbearer[ \t]+\S+|\b(?:sk-|gh[pousr]_|github_pat_)[\w-]{8,}/gi;
const email = /[\w.+%-]{1,64}@[\w.-]{1,253}\.[a-z]{2,63}/gi;

const excluded = "Excluded by Context privacy. Choose a different source.";

export function redact(text, personal) {
  if (text.length > limits.characters)
    throw new InspectionError("Reduce document text to 100,000 characters.");
  if (text.includes("\0") || /-----BEGIN [\w ]*PRIVATE KEY-----/i.test(text))
    throw new InspectionError(
      "Could not inspect this content. Choose plain text without private keys.",
    );
  const safe = text.replace(credential, "[credential]");
  const masked = personal ? safe.replace(email, "[email]") : safe;
  if (masked.length > limits.characters)
    throw new InspectionError(
      "Masked text exceeds 100,000 characters. Shorten the source.",
    );
  return masked;
}

export function inspectName(name, policy) {
  const label = name.trim().normalize("NFKC");
  const generated = generatedFile.test(label);
  if (
    privateFile.test(label) ||
    name.includes("\0") ||
    (generated && policy.generated) ||
    redact(label, true) !== label
  )
    throw new InspectionError(excluded);
  return generated;
}

export function inspectSource(source, policy) {
  const generated = inspectName(source.name, policy) || source.generated;
  if (generated && policy.generated) throw new InspectionError(excluded);
  return {
    ...source,
    generated,
    text: redact(source.text, policy.personal || source.personal),
  };
}

export function project(docs, policy) {
  const accepted = [];
  let remaining =
    limits.characters - docs.reduce((n, d) => n + d.text.length, 0);
  let omitted = 0,
    failed = 0;
  for (const doc of docs) {
    try {
      const safe = inspectSource(doc, policy);
      const growth = safe.text.length - doc.text.length;
      if (growth > remaining)
        throw new InspectionError("Insufficient room for masking.");
      remaining -= growth;
      accepted.push(safe);
    } catch (error) {
      if (error.message === excluded) omitted++;
      else failed++;
    }
  }
  return { accepted, excluded: omitted, failed };
}
