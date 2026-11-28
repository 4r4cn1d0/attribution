"""Probe rules_78b.launch_allowed (read only): every combination of a value list as balance, cap and price; the only
outcomes allowed are True, False and Refused. Also the exact size from which the cent arithmetic refuses, cents()
unchanged, and the Refused text per case."""
import sys, json, math, random, itertools, collections, decimal
sys.path.insert(0, sys.argv[1])
import rules_78b as R

special = [0, 0.0, -0.0, 1, -1, 1.85, 44.85, 21.0, 1e-320, 5e-324, 1e-30, 1e24, 1e25, 9.99e25, 9.999999999999999e25,
           1e26, -1e26, 1.0000000000000002e26, 1e27, 1e30, 1e100, 1e154, 1e155, 1e200, 1.7976931348623157e308,
           -1.7976931348623157e308, 10 ** 25, 10 ** 26 - 1, 10 ** 26, 10 ** 27, 10 ** 308, 10 ** 309, 10 ** 400,
           -10 ** 400, float("inf"), -float("inf"), float("nan"), None, "1", True, False, [1], {"a": 1}, 2 ** 53,
           decimal.Decimal("1"), 1 + 0j]
random.seed(20261128)
rand = [random.choice([-1, 1]) * random.uniform(1, 10) * 10.0 ** random.randint(-30, 307) for _ in range(40)]
values = special + rand
kinds = collections.Counter()
other = []
texts = collections.Counter()
for a, b, c in itertools.product(values, repeat=3):
    try:
        out = R.launch_allowed(a, b, price=c)
        kinds["answer" if out is True or out is False else f"other value {out!r}"] += 1
    except R.Refused as exc:
        kinds["Refused"] += 1
        texts[str(exc)[:60]] += 1
    except BaseException as exc:      # anything else is a fault of the rule
        kinds[type(exc).__name__] += 1
        if len(other) < 12:
            other.append((repr(a)[:30], repr(b)[:30], repr(c)[:30], type(exc).__name__))
edge = {}
for x in (9.99e25, 9.999999999999999e25, 1e26, 1.0000000000000002e26):
    for label, call in (("balance", lambda: R.launch_allowed(x, 1)), ("cap x price (price 1.0)", lambda: R.launch_allowed(1.0, x, price=1.0))):
        try:
            edge[f"{label} {x!r}"] = call()
        except R.Refused as exc:
            edge[f"{label} {x!r}"] = "Refused: " + str(exc)[:40]
cents = {}
for x in (1e25, 1e26, 10 ** 308, float("inf")):
    try:
        cents[repr(x)[:12]] = R.cents(x)
    except BaseException as exc:
        cents[repr(x)[:12]] = type(exc).__name__
print(json.dumps({"combinations": len(values) ** 3, "outcomes": kinds, "not Refused and not an answer": other,
                  "refusal texts": texts.most_common(6), "edge": edge, "cents()": cents,
                  "decimal precision": decimal.getcontext().prec}, indent=1, default=str))
