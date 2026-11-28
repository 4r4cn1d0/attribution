"""R-91 fix round 2: inserts section 4d (new_tests_f2.py.txt) into tests/test_gated_78b.py, before section 5.
Idempotent: an earlier section 4d is replaced.

    python3 edit_tests_2.py KIT
"""
import pathlib, sys

kit = pathlib.Path(sys.argv[1])
path = kit / "tests" / "test_gated_78b.py"
text = path.read_text()
new = (pathlib.Path(__file__).resolve().parent / "new_tests_f2.py.txt").read_text()
START = "# ===== 4d. R-91 fix round 2 "
END = "# ===== 5. orchestrate.py: the gated step and the stdin hand-over ="
assert text.count(END) == 1 and new.startswith(START) and new.endswith("\n\n\n")
if START in text:
    assert text.count(START) == 1
    text = text[:text.index(START)] + text[text.index(END):]
assert text[:text.index(END)].endswith("\n\n\n")
text = text.replace(END, new + END)
assert text.count(START) == 1 and text.count(END) == 1
path.write_text(text)
print("section 4d:", new.count("\ndef test_"), "tests,", len(new.splitlines()), "lines")
