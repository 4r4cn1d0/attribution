"""R-91 fix round 7, second edit: the round-4 documents test's set of R9x mutant families gets this round's R95 (the
same one-line change rounds 4 and 5 made for R93 and R94). One find text, exactly once.   python3 edit_7b.py KIT"""
import pathlib, sys
path = pathlib.Path(sys.argv[1]) / "tests" / "test_gated_78b.py"
body = path.read_text()
find = '    assert families == {"R91", "R91F1", "R91F2", "R91F3", "R93", "R94"}\n'
assert body.count(find) == 1, body.count(find)
path.write_text(body.replace(find, '    assert families == {"R91", "R91F1", "R91F2", "R91F3", "R93", "R94", "R95"}\n'))
print("tests/test_gated_78b.py 1 replacement")
