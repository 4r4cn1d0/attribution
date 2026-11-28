"""R-91 fix round 5 (R-94 point 6): two more README phrases (no figure of the account). Each find text exactly once.
    python3 edit_docs_5b.py KIT"""
import pathlib, sys
kit = pathlib.Path(sys.argv[1])
path = kit / "README.md"
text = path.read_text()
for find, replace in (
    ("`spendRate.current` and `spendRate.limit`. This file holds no figure of the account. These two routes are the\n"
     "fallback if GraphQL stops working.",
     "`spendRate.current` and `spendRate.limit` (R-94: no kit file holds a figure of the account). These two routes are\n"
     "the fallback if GraphQL stops working."),
    ("with `limit=100` and with `limit=1`; the account had one pod, so a real second page is not seen yet |",
     "with `limit=100` and with `limit=1`; the whole listing came in one page, so a real second page is not seen yet |"),
):
    assert text.count(find) == 1, find[:60]
    text = text.replace(find, replace)
path.write_text(text)
