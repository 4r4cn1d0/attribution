"""R-91 fix round 5 (R-94): the code and document edits. Each find text must occur exactly once.
    python3 edit_code_docs_5.py KIT"""
import pathlib, sys
kit = pathlib.Path(sys.argv[1])
EDITS = {}


def e(name, find, replace):
    EDITS.setdefault(name, []).append((find, replace))


# ----- rules_78b.py: launch_allowed only (R-94 point 5, VX-8) ---------------------------------------------------------
e("rules_78b.py",
  '''    price that is not a finite number raises Refused (A-V4), never a decimal or type error."""
    free = Decimal(repr(cents(finite(free_after_commitments_usd))))
    need = Decimal(repr(cents(finite(cap_h) * finite(price))))
    floor = Decimal(repr(cents(RESERVE_USD + GATE_B_HOLD_USD)))
''',
  '''    price that is not a finite number raises Refused (A-V4), never a decimal or type error. R-94 (VX-8): a finite
    number too large for the cent arithmetic raises Refused too (a balance, or a cap x price, of 1e26 or more, or a
    cap x price that is infinite as a float): Decimal's quantize raises InvalidOperation for it, which is caught
    here. cents() is unchanged."""
    from decimal import InvalidOperation     # R-94: imported here, so that the ruling changes this function only
    try:
        free = Decimal(repr(cents(finite(free_after_commitments_usd))))
        need = Decimal(repr(cents(finite(cap_h) * finite(price))))
    except InvalidOperation:                 # R-94 (VX-8): a finite number too large for the guard's cents
        raise Refused("a balance, cap or price is too large for the guard's cent arithmetic") from None
    floor = Decimal(repr(cents(RESERVE_USD + GATE_B_HOLD_USD)))
''')

# ----- RULES-78B.md ---------------------------------------------------------------------------------------------------
e("RULES-78B.md",
  "  not a finite number (A-V4), an integer too large for a float included (R-93).\n",
  "  not a finite number (A-V4), an integer too large for a float included (R-93), and a finite number too large for\n"
  "  the cent arithmetic (R-94: 1e26 or more as the balance or as cap × price). It raises `Refused` only, never\n"
  "  `decimal.InvalidOperation`.\n")

# ----- budget.py: two docstrings (R-94 points 3 and 6) ----------------------------------------------------------------
e("budget.py",
  '''on 28 Nov 2026 (the lead's read-only calls; README.md, "The RunPod API", has the values). They are the fallback if
GraphQL stops working; this file does not call them.
''',
  '''on 28 Nov 2026 (the lead's read-only calls). They are the fallback if GraphQL stops working; this file does not call
them.
''')
e("budget.py",
  '''    recorded in more than one kit folder (a copied hosts folder) keeps the LATEST of those caps, whichever folder
    sorts last (R-93, VM-8)."""
''',
  '''    recorded in more than one kit folder (a copied hosts folder) keeps the LATEST of those caps, whichever folder
    sorts last (R-93, VM-8). The caps are compared as times, and if one of them cannot be read as a time with a zone
    the comparison raises (TypeError or ValueError): budget.py then ends non-zero (not the guard's own exit 3), which
    every caller takes as a refusal, for a stopped pod too (R-94, VX-4: the safe side, kept on purpose)."""
''')

# ----- host.py: docstrings only (R-94 point 7) ------------------------------------------------------------------------
e("host.py",
  '''                        stopped pod (so ssh.direct is read only while RUNNING). A live trace of 24 Nov 2026 (R-93,
                        VR-4) showed more: the 201 reply said RUNNING at once, port 22 came about 33 s later, and
                        an EXITED pod still listed its runtime port for some seconds. runtime.ports is read in
                        EVERY status, so a stopped pod's record can keep its last address, as the v1 records did;
                        host.py ssh to it then ends in ssh's 15 s connection timeout, not in a refusal.
''',
  '''                        stopped pod (so ssh.direct is read only while RUNNING). The account's last create (24 Nov
                        2026, over REST v2) showed more (R-93, VR-4): the 201 reply said RUNNING at once, port 22
                        came about 33 s later, and an EXITED pod still listed its runtime port for some seconds.
                        runtime.ports is read in EVERY status, so a stopped pod's record can keep its last address,
                        as the v1 records did; host.py ssh to it then ends in ssh's 15 s connection timeout, not in
                        a refusal.
''')
e("host.py",
  '''    so this guard and budget.counted_price() share one rule for what a price is. Measured: ``cost`` 2.19 on a stopped
    pod (28 Nov) and in a 201 create reply and RUNNING reads (24 Nov); 2.19 is the catalog's secure price of this
    GPU. The v2 file says ``cost`` is returned in every status; PROVISIONING, STARTING and ERROR are not measured."""
''',
  '''    so this guard and budget.counted_price() share one rule for what a price is. Measured: ``cost`` 2.19 on a stopped
    pod (28 Nov) and in the 201 reply and the RUNNING reads of the account's last create (24 Nov 2026, over REST v2);
    2.19 is the catalog's secure price of this GPU. The v2 file says ``cost`` is returned in every status;
    PROVISIONING, STARTING and ERROR are not measured."""
''')

# ----- README.md (R-94 points 6 and 7) --------------------------------------------------------------------------------
e("README.md",
  '''## Money (the stage-1 kit's rules; two changed by R-91 and R-92)

The two changed rules are in "The RunPod API" below: which pods the budget guard counts and at what price (R-91:
by v2's status; a counted pod without a price counts at $10/h), and the create-time price guard (R-92: a price that
is not above 0 is refused too). Everything else in this section is the stage-1 kit's.
''',
  '''## Money (the stage-1 kit's rules; three changed by R-91, R-92 and R-93)

Two of the three changed rules are in "The RunPod API" below: which pods the budget guard counts and at what price
(R-91: by v2's status; a counted pod without a price counts at $10/h), and the create-time price guard (R-92: a
price that is not above 0 is refused too). R-93: a pod id recorded in two kit folders counts to the later of its
caps; if one of those caps is not a time with a zone, the guard refuses. Everything else in this section is the
stage-1 kit's.
''')
e("README.md",
  '''the kit does not call it. Measured on 28 Nov 2026 11:02 UTC (the lead's read-only calls): `GET /v2/billing/balance`
answered 200 with `{"balanceAmount": 9.367155366, "billingMode": "PREPAID"}` while the GraphQL balance was 9.37,
and `GET /v2/account/limits` answered 200 with `spendRate {current: 0.021, limit: 80}`. These two routes are the
fallback if GraphQL stops working. The stage-1 kit (`runkit/stage1-olmo/`, frozen) still names REST v1.
''',
  '''the kit does not call it. Measured on 28 Nov 2026 11:02 UTC (the lead's read-only calls): `GET /v2/billing/balance`
answered 200 with the fields `balanceAmount` and `billingMode`, and `GET /v2/account/limits` answered 200 with
`spendRate.current` and `spendRate.limit`. This file holds no figure of the account. These two routes are the
fallback if GraphQL stops working. The stage-1 kit (`runkit/stage1-olmo/`, frozen) still names REST v1.
''')
e("README.md",
  "the `runtime.ports[]` item is read in every status. A live trace of 24 Nov 2026 showed a stopped pod (`EXITED`) "
  "that still listed its runtime port for some seconds,",
  "the `runtime.ports[]` item is read in every status. The account's last create (24 Nov 2026, over REST v2) showed "
  "a stopped pod (`EXITED`) that still listed its runtime port for some seconds,")
e("README.md",
  '''**Statuses.** The v2 file says that a created pod starts as `PROVISIONING`, then `STARTING`, then `RUNNING`; a live
create of 24 Nov 2026 (another kit of this project, over REST v2) answered `RUNNING` in its 201 reply, and its SSH
port came about 33 s later. So the kit reads no order of statuses into a reply. Only the exact status `EXITED`
''',
  '''**Statuses.** The v2 file says that a created pod starts as `PROVISIONING`, then `STARTING`, then `RUNNING`; the
account's last create (24 Nov 2026, over REST v2) answered `RUNNING` in its 201 reply, and its SSH port came about
33 s later. So the kit reads no order of statuses into a reply. Only the exact status `EXITED`
''')
e("README.md",
  '''for what a price is). Measured: `cost` 2.19 on a stopped pod (28 Nov) and in a 201 create reply and `RUNNING` reads
(24 Nov); 2.19 is the catalog's secure price of this GPU. The v2 file says it is returned in every status
''',
  '''for what a price is). Measured: `cost` 2.19 on a stopped pod (28 Nov) and in the 201 reply and the `RUNNING` reads
of the account's last create (24 Nov 2026, over REST v2); 2.19 is the catalog's secure price of this GPU. The v2
file says it is returned in every status
''')
e("README.md",
  '''Tests: `tests/test_gated_78b.py` sections 4b, 4c and 4d (the `test_r91_*` tests; 4c holds fix round 1's and 4d fix
rounds 2's, 3's and 4's, the `test_r91_f3_*` and `test_r91_f4_*` tests), against''',
  '''Tests: `tests/test_gated_78b.py` sections 4b, 4c and 4d (the `test_r91_*` tests; 4c holds fix round 1's and 4d fix
rounds 2's to 5's, the `test_r91_f3_*`, `test_r91_f4_*` and `test_r91_f5_*` tests), against''')
e("README.md",
  '''in the foreground when under 10 minutes): `tests/run_mutants_78b.py` (T2 and K1; R-92's `R92-m-*` and R-93's
`R93-m-rules-*` for `price_allowed` and `finite`), `tests/run_mutants_runner_78b.py`
''',
  '''in the foreground when under 10 minutes): `tests/run_mutants_78b.py` (T2 and K1; R-92's `R92-m-*`, R-93's
`R93-m-rules-*` and R-94's `R94-m-rules-*` for `price_allowed`, `finite` and `launch_allowed`),
`tests/run_mutants_runner_78b.py`
''')
e("README.md",
  "`R91-m-*`, its fix rounds 1 to 3's `R91F1-m-*`, `R91F2-m-*` and `R91F3-m-*`, and fix round 4's `R93-m-*`).\n",
  "`R91-m-*`, its fix rounds 1 to 3's `R91F1-m-*`, `R91F2-m-*` and `R91F3-m-*`, fix round 4's `R93-m-*` and fix\n"
  "round 5's `R94-m-*`).\n")

bad = 0
texts = {}
for name, pairs in EDITS.items():
    text = (kit / name).read_text()
    for find, replace in pairs:
        if text.count(find) != 1:
            print("NOT ONCE", name, text.count(find), repr(find[:90])); bad += 1
            continue
        text = text.replace(find, replace)
    texts[name] = text
if bad:
    sys.exit(1)
for name, text in texts.items():
    (kit / name).write_text(text)
    print("edited", name, len(EDITS[name]))
