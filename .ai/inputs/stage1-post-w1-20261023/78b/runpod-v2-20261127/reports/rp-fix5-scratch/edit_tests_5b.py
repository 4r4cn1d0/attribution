"""R-91 fix round 5: two corrections to the tests edit_tests_5.py wrote (found at their first run).
    python3 edit_tests_5b.py KIT"""
import pathlib, sys
kit = pathlib.Path(sys.argv[1])
for name, find, replace in (
    ("tests/test_gated_78b.py",
     "            named[str(rel)] = (body.count(date), body.lower().count(phrase))\n",
     "            named[str(rel)] = (body.count(date), body.lower().count(phrase.lower()))\n"),
    ("tests/test_rules_78b.py",
     "    assert outcome(44.85, 21.0) is True and outcome(44.84, 21.0) is False\n",
     "    assert outcome(109.34, 10.5) is True and outcome(109.33, 10.5) is False      # the hold set above: $83.91\n"),
):
    path = kit / name
    text = path.read_text()
    assert text.count(find) == 1, find
    path.write_text(text.replace(find, replace))
