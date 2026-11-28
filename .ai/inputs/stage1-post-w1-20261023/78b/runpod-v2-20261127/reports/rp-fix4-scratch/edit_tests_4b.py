"""Fix round 4, second step: the two VT-2 tests (the writers of the recorded caps) go BEFORE the VM-4 tests, so that
the mutant on pod.json's cap is first killed by its own test (VT-11's point: a kill recorded under the right test);
one README phrase.   python3 edit_tests_4b.py KIT"""
import pathlib, re, sys
kit = pathlib.Path(sys.argv[1])
path = kit / "tests" / "test_gated_78b.py"
text = path.read_text()
start = text.index("def test_r91_f4_an_extension_written_by_extend_cap_is_the_cap_the_budget_counts(")
end = text.index("def test_r91_f4_a_create_intent_counts_until_its_cap_also_above_fifteen_hours(")
block = text[start:end]
assert block.count("\ndef test_") == 1 and block.startswith("def test_r91_f4_an_extension") and block.endswith("\n\n\n")
text = text[:start] + text[end:]
anchor = '@pytest.mark.parametrize("cost", [0, 12, None])\n@pytest.mark.parametrize("after_stop", ["PROVISIONING", "RUNNING"])\n'
assert text.count(anchor) == 1
text = text.replace(anchor, block + anchor)
path.write_text(text)
readme = kit / "README.md"
body = readme.read_text()
old = ('text ends "stop confirmed: False" and `price-guard-stop.json` holds `"confirmed": false`: the pod may still be up,\n'
       '`pod.json` stays, and the budget guard goes on counting the pod.\n')
new = ('text ends "stop confirmed: False" and `price-guard-stop.json` holds `"confirmed": false` under `stop`: the pod may\n'
       'still be up, `pod.json` stays, and the budget guard goes on counting the pod.\n')
assert body.count(old) == 1
readme.write_text(body.replace(old, new))
names = re.findall(r"^def (test_r91_f[34]_\w+)\(", text, re.M)
print("\n".join(names[-22:]))
