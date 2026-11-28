"""Compare two versions of a Python file: are the syntax trees equal once every docstring is removed? If not, which
top-level functions/classes differ (by their own tree without docstrings)? Comments are not in a tree: the changed
comment lines are listed from a line diff of the tokenised COMMENT tokens."""
import ast, sys, io, tokenize, pathlib

def strip(tree):
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            body = node.body
            if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) and isinstance(body[0].value.value, str):
                node.body = body[1:] or [ast.Pass()]
    return tree

def comments(text):
    return [t.string for t in tokenize.generate_tokens(io.StringIO(text).readline) if t.type == tokenize.COMMENT]

old, new = (pathlib.Path(p).read_text() for p in sys.argv[1:3])
a, b = strip(ast.parse(old)), strip(ast.parse(new))
same = ast.dump(a) == ast.dump(b)
print("trees equal without docstrings:", same)
if not same:
    da = {n.name: ast.dump(n) for n in a.body if hasattr(n, "name")}
    db = {n.name: ast.dump(n) for n in b.body if hasattr(n, "name")}
    print("  differing top-level defs:", sorted(k for k in set(da) | set(db) if da.get(k) != db.get(k)))
    rest_a = [ast.dump(n) for n in a.body if not hasattr(n, "name")]
    rest_b = [ast.dump(n) for n in b.body if not hasattr(n, "name")]
    print("  other top-level statements equal:", rest_a == rest_b)
ca, cb = comments(old), comments(new)
print("comment tokens equal:", ca == cb, "| added:", [c for c in cb if c not in ca], "| removed:", [c for c in ca if c not in cb])
