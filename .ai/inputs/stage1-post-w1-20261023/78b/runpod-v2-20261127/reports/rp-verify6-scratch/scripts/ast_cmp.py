"""Compare two versions of a Python file: the syntax tree without docstrings, per top-level node; and the comment
tokens. Prints which top-level nodes differ and the comment lines that differ.   python3 -I ast_cmp.py OLD NEW"""
import ast, io, sys, tokenize, difflib

def strip(tree):
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            body = node.body
            if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) \
                    and isinstance(body[0].value.value, str):
                node.body = body[1:] or [ast.Pass()]
    return tree

def nodes(path):
    tree = strip(ast.parse(open(path).read()))
    out = []
    for n in tree.body:
        name = getattr(n, "name", None) or (ast.unparse(n.targets[0]) if isinstance(n, ast.Assign) else type(n).__name__)
        out.append((name, ast.dump(n)))
    return out

def comments(path):
    return [t.string for t in tokenize.generate_tokens(io.StringIO(open(path).read()).readline) if t.type == tokenize.COMMENT]

old, new = sys.argv[1:3]
a, b = nodes(old), nodes(new)
print("top-level nodes:", len(a), len(b), "tree equal:", a == b)
if a != b:
    da, db = dict(a), dict(b)
    for name in sorted(set(da) | set(db), key=str):
        if da.get(name) != db.get(name):
            print("  differs:", name)
ca, cb = comments(old), comments(new)
print("comment tokens:", len(ca), len(cb), "equal:", ca == cb)
for line in difflib.unified_diff(ca, cb, lineterm="", n=0):
    if line[:1] in "+-" and line[:3] not in ("+++", "---"):
        print("  ", line[:200])
