const cosineFloor = 0.5;
const reciprocal = (rank) => (rank ? 1 / (60 + rank) : 0);
const key = ({ name, start }) => name + ":" + start;

export function fuseRanks(rows, lexicalHits, similarity) {
  const lexical = new Map(lexicalHits.map((row, i) => [key(row), i + 1]));
  const candidates = rows.map((row) => ({
    row,
    bm25: lexical.get(key(row)),
    cosine: similarity(row),
  }));
  candidates
    .filter((item) => item.cosine >= cosineFloor)
    .sort((a, b) => b.cosine - a.cosine)
    .forEach((item, i) => {
      item.semantic = i + 1;
    });
  return candidates
    .filter((item) => item.bm25 || item.semantic)
    .map(({ row, bm25, cosine, semantic }) => {
      const score = reciprocal(bm25) + reciprocal(semantic);
      const reason = `BM25 rank ${bm25 ?? "-"}, cosine ${cosine?.toFixed(4) ?? "-"} rank ${semantic ?? "-"}, RRF ${score.toFixed(6)}`;
      return { ...row, selected: true, reason, score };
    })
    .sort((a, b) => b.score - a.score);
}
