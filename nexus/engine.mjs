export const limits = Object.freeze({
  documents: 20,
  characters: 100000,
  sentences: 1000,
  question: 500,
  nodes: 12,
  limit: 20,
});

export const defaultAnswers = 3;

export function initialGraph() {
  return {
    nodes: [
      {
        id: "source",
        type: "source",
        label: "Documents",
        x: 0,
        y: 0,
        limit: 20,
      },
      { id: "search", type: "search", label: "Search", x: 252, y: 0, limit: 5 },
      {
        id: "answer",
        type: "answer",
        label: "Answer",
        x: 504,
        y: 0,
        limit: defaultAnswers,
      },
    ],
    edges: [
      { from: "source", to: "search" },
      { from: "search", to: "answer" },
    ],
  };
}

const present = (value) => typeof value === "string" && value.trim().length > 0;

function ordered({ nodes, edges }) {
  const path = [];
  let current = nodes.find((n) => n.type === "source");
  while (current && !path.includes(current)) {
    path.push(current);
    const next = edges.find((e) => e?.from === current.id);
    current = nodes.find((n) => n.id === next?.to);
  }
  return path;
}

export function validate(graph) {
  if (
    !Array.isArray(graph?.nodes) ||
    !Array.isArray(graph.edges) ||
    graph.nodes.length < 3 ||
    graph.nodes.length > limits.nodes
  )
    return "Use 3 to 12 nodes, including a source, search and answer.";
  const { nodes, edges } = graph;
  for (const node of nodes) {
    if (!present(node?.id) || !present(node.label))
      return "Give each node an ID and a name.";
    if (
      !Number.isInteger(node.limit) ||
      node.limit < 1 ||
      node.limit > limits.limit
    )
      return "Set each limit to a whole number from 1 to 20.";
  }
  if (new Set(nodes.map((n) => n.id)).size !== nodes.length)
    return "Use unique node IDs.";
  if (
    edges.length !== nodes.length - 1 ||
    ordered(graph).length !== nodes.length
  )
    return "Connect every node in one path starting at a source, without loops or branches.";
  const types = ordered(graph).map((n) => n.type);
  if (
    types[1] !== "search" ||
    types.at(-1) !== "answer" ||
    types.slice(2, -1).some((t) => t !== "filter")
  )
    return "Connect source to search, then optional filters, then answer.";
  return "";
}

const stop = new Set(
  "a an and are at be did do does for from how in is it of on or that the to was were what when where which who why with".split(
    " ",
  ),
);

function terms(text) {
  return Array.from(
    text
      .normalize("NFC")
      .toLowerCase()
      .matchAll(/[\p{L}\p{M}\p{N}]+/gu),
    (m) => m[0],
  ).filter((t) => !stop.has(t));
}

export function keywordCounts(text) {
  const counts = new Map();
  for (const word of terms(text)) {
    counts.set(word, (counts.get(word) ?? 0) + 1);
  }
  return [...counts];
}

export const isSymbol = (value) =>
  /^[$_\p{ID_Start}][$\p{ID_Continue}\u200c\u200d]*$/u.test(value);

function planSearch(text) {
  const phrase = /^"([^"]+)"$/u.exec(text);
  if (phrase && present(phrase[1])) return { kind: "phrase", value: phrase[1] };

  const marked = /^`([^`]+)`$/u.exec(text);
  const symbol = marked ? marked[1] : text;
  if (isSymbol(symbol) && (marked || symbol.includes("_")))
    return { kind: "identifier", value: symbol };

  return { kind: "bm25", keywords: queryTerms(text) };
}

function queryTerms(text) {
  const keywords = new Set(terms(text));
  if (!keywords.size)
    throw Error("Include a subject or keyword in your question.");
  return keywords;
}

export function repositoryKeywords(question) {
  if (
    !present(question) ||
    question.length > limits.question ||
    /^(?:"[^"]*"|`[^`]*`)$/u.test(question.trim())
  )
    throw Error(
      "Use up to 500 characters of keywords. Select source IDs for exact search.",
    );
  return queryTerms(question);
}

export function rankRepository(
  names,
  index,
  keywords,
  fuse,
  limit = defaultAnswers,
) {
  const rows = [];
  for (const name of names) {
    const offsets = Object.keys(index.get(name).counts);
    if (offsets.length > limits.sentences)
      throw Error("Oversized passage index.");
    for (const offset of offsets) rows.push({ name, start: Number(offset) });
  }
  const hits = rankKeywords(
    rows,
    keywords,
    ({ name, start }) => index.get(name).counts[start],
  ).filter((row) => row.selected);
  if (!fuse) return hits.slice(0, limit);
  const ranked = fuse(rows, hits);
  // Keep one broad lexical match when semantic agreement on fragments fills the shortlist.
  let best = 0,
    coverage = 1;
  if (keywords.size > 1) {
    for (const [i, { name, start }] of ranked.entries()) {
      const words = index.get(name).counts[start];
      const n = words.filter(([word]) => keywords.has(word)).length;
      if (n > coverage) {
        best = i;
        coverage = n;
      }
    }
  }
  if (best >= defaultAnswers) {
    const [match] = ranked.splice(best, 1);
    match.reason += ", retained for " + coverage + " distinct query terms";
    ranked.splice(defaultAnswers - 1, 0, match);
  }
  return ranked.slice(0, limit);
}

function containsIdentifier(text, symbol) {
  for (const [token] of text.matchAll(/[$\p{ID_Continue}\u200c\u200d]+/gu)) {
    if (token === symbol) return true;
  }
  return false;
}

export function validateDocuments(docs) {
  if (!Array.isArray(docs) || !docs.length || docs.length > limits.documents)
    throw Error(
      "Keep 1 to 20 documents. Remove a source before adding another.",
    );
  const names = new Set();
  let size = 0;
  for (const doc of docs) {
    if (!present(doc?.name) || !present(doc.text))
      throw Error("Give each document a name and text.");
    if (names.has(doc.name.trim()))
      throw Error("Give each document a unique name.");
    names.add(doc.name.trim());
    size += doc.text.length;
  }
  if (size > limits.characters)
    throw Error(
      "The tab holds 100,000 UTF-16 units. Remove a stored source or shorten the text.",
    );
}

export function selectionSize(docs) {
  validateDocuments(docs);
  const enabled = docs.filter((d) => d.enabled);
  return enabled.length ? passages(enabled, enabled.length).length : 0;
}

export function* passageRows(name, text) {
  let cursor = 0;
  for (const separator of text.matchAll(/\n|(?<=[.!?。！？])\s+|$/gu)) {
    const excerpt = text.slice(cursor, separator.index).trim();
    if (excerpt)
      yield { name, text: excerpt, start: text.indexOf(excerpt, cursor) };
    cursor = separator.index + separator[0].length;
  }
}

export function splitPassages(name, text) {
  return Array.from(passageRows(name, text));
}

export function passages(docs, limit) {
  validateDocuments(docs);
  const rows = docs
    .slice(0, limit)
    .flatMap(({ name, text }) => splitPassages(name, text));
  if (rows.length > limits.sentences)
    throw Error(
      "Select up to 1,000 passages. Shorten the text or deselect another source.",
    );
  return rows;
}

function rank(rows, plan, lookup) {
  if (plan.kind === "bm25") return rankKeywords(rows, plan.keywords, lookup);
  return rows.map((row) => {
    const selected =
      plan.kind === "identifier"
        ? containsIdentifier(row.text, plan.value)
        : row.text.includes(plan.value);
    const reason = selected
      ? "Exact " + plan.kind + " match"
      : "No exact " + plan.kind + " match";
    return { ...row, selected, reason, score: Number(selected) };
  });
}

function rankKeywords(rows, query, lookup) {
  const frequency = new Map();
  const indexed = rows.map((row) => {
    const words = lookup?.(row) ?? keywordCounts(row.text);
    const counts = new Map();
    let length = 0;
    for (const [word, count] of words) {
      length += count;
      if (!query.has(word)) continue;
      counts.set(word, count);
      frequency.set(word, (frequency.get(word) ?? 0) + 1);
    }
    return { row, counts, length };
  });
  const average =
    indexed.reduce((sum, item) => sum + item.length, 0) / rows.length;
  return indexed
    .map(({ row, counts, length }) => {
      let score = 0;
      for (const [word, count] of counts) {
        const hits = frequency.get(word);
        const idf = Math.log1p((rows.length - hits + 0.5) / (hits + 0.5));
        score +=
          (idf * count * 2.2) /
          (count + 1.2 * (0.25 + (0.75 * length) / average));
      }
      const reason = score
        ? "Matched " + [...counts.keys()].join(", ")
        : "No matching terms";
      return { ...row, score, selected: score > 0, reason };
    })
    .sort((a, b) => b.score - a.score);
}

export function run(graph, docs, question, lookup) {
  const started = performance.now();
  const error = validate(graph);
  if (error) throw Error(error);
  if (!present(question) || question.length > limits.question)
    throw Error("Ask a question of up to 500 characters.");
  const plan = planSearch(question.trim());

  let evidence, answer, output;
  const steps = ordered(graph).map(({ id, label, type, limit }) => {
    const start = performance.now();
    let input = output;
    if (type === "source") {
      evidence = passages(docs, limit);
      input = docs
        .slice(0, limit)
        .map((d) => d.name)
        .join(", ");
      output = evidence.length + " passages";
    } else {
      if (type === "search") {
        input += " · " + question;
        evidence = rank(evidence, plan, lookup);
      }
      const matches = evidence.filter((e) => e.selected);
      for (const excluded of matches.slice(limit)) {
        excluded.selected = false;
        excluded.reason = label + " kept only the top " + limit;
      }
      output = Math.min(matches.length, limit) + " excerpts";
      if (type === "answer") {
        answer = matches
          .slice(0, limit)
          .map((e) => e.text)
          .join("\n");
        output = answer || "No matches";
      }
    }
    return { id, label, input, output, ms: performance.now() - start };
  });
  return {
    question,
    strategy: plan.kind,
    symbol: plan.kind === "identifier" ? plan.value : undefined,
    answer,
    evidence,
    steps,
    ms: performance.now() - started,
  };
}
