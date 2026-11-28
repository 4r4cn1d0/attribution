"""Second check beside ast_cmp.py: the two files' token streams without comments, without blank-line and line-break
filler, and without docstring tokens (a string that is the first statement of a module, class or function).
    python3 -I code_tokens_cmp.py OLD NEW"""
import ast, io, sys, tokenize


def doc_positions(source):
    out = set()
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                out.add((first.value.lineno, first.value.col_offset))
    return out


def code_tokens(path):
    source = open(path).read()
    docs = doc_positions(source)
    skip = {tokenize.COMMENT, tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT, tokenize.ENDMARKER}
    toks, doc_n, comments = [], 0, 0
    for t in tokenize.generate_tokens(io.StringIO(source).readline):
        if t.type == tokenize.COMMENT:
            comments += 1
        if t.type in skip:
            continue
        if t.type == tokenize.STRING and t.start in docs:
            doc_n += 1
            continue
        toks.append((tokenize.tok_name[t.type], t.string))
    return toks, doc_n, comments


old, new = sys.argv[1:3]
(a, da, ca), (b, db, cb) = code_tokens(old), code_tokens(new)
print(f"code tokens: {len(a)} {len(b)} equal: {a == b} | docstring tokens left out: {da} {db} | comment tokens: {ca} {cb}")
sys.exit(0 if a == b else 1)
