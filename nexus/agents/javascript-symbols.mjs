import { parse, parseExpressionAt } from "acorn";

function syntaxTree({ text, extension }) {
  const options = { ecmaVersion: "latest", locations: true };
  const sourceType = extension === ".cjs" ? "commonjs" : "module";
  try {
    return parse(text, { ...options, sourceType });
  } catch (error) {
    if (extension !== ".js" || !(error instanceof SyntaxError)) throw error;
    return parse(text, { ...options, sourceType: "script" });
  }
}

function childRole(node, field, role) {
  if (field === "id") {
    return node.type === "FunctionDeclaration" ||
      node.type === "ClassDeclaration"
      ? "definition"
      : null;
  }
  if (node.type === "CallExpression" && field === "callee") return "call";
  if ((field === "key" || field === "property") && !node.computed) return null;
  if (["label", "params", "param", "exported"].includes(field)) return null;
  if (
    field === "left" &&
    (node.operator === "=" ||
      ["AssignmentPattern", "ForOfStatement", "ForInStatement"].includes(
        node.type,
      ))
  )
    return null;
  if (["RestElement", "ArrayPattern", "ObjectPattern"].includes(node.type))
    return null;
  if (node.type === "Property" && field === "value") return role;
  return "reference";
}

export function findSymbols({ files, query, navigation }) {
  return files.map((file) => {
    const lines = new Set();
    function visit(node, role) {
      if (!node?.type) return;
      if (node.type === "Identifier") {
        if (
          role === navigation &&
          node.name === query &&
          file.text.slice(node.start, node.end) === query
        )
          lines.add(node.loc.start.line);
        return;
      }
      if (node.type === "MetaProperty" || node.type.endsWith("Specifier"))
        return;
      for (const [key, value] of Object.entries(node)) {
        const next = childRole(node, key, role);
        if (Array.isArray(value)) {
          for (const child of value) visit(child, next);
        } else visit(value, next);
      }
    }
    const tree = syntaxTree(file);
    const expression = parseExpressionAt(query, 0, {
      ecmaVersion: "latest",
      sourceType: tree.sourceType,
    });
    if (expression.type !== "Identifier")
      throw new SyntaxError("Expected a JavaScript identifier.");
    visit(tree, null);
    return [...lines].sort((a, b) => a - b).slice(0, 4);
  });
}
