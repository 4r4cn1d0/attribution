# Lead rulings for the 7-8B kit's block A and B build (GI XI, 8 Nov 2026)

Recorded 2026-11-08T14:13 UTC by General Implementation XI (GI XI), the main-study lead, under the user's delegation
(no approval questions for planned steps; the ambitious default with a pre-set fallback; the frozen money and
blinding rules apply). Source: the read-only planning scout's plan
`.ai/inputs/stage1-post-w1-20261023/78b/build-round-20261105/plan-ab.md` (PLAN-AB; copied into the records with this
round; its open items O1-O16 and simplifications S1-S3 are its ids). These rulings were made after the stage-1
reading and before any 7-8B scorer output or repair outcome; none reads a 1B repair outcome. Part 1 (frozen), Part 2
(the committed draft and its amendment 1), RUL, ADD, PP, DES (all four sets) and GXI stand. Where a ruling below
needs Part 2's text to change, the change is made in Part 2's draft parts at the next text round, before the freeze.

## The build's shape

- **B-1. Tracks and order.** PLAN-AB §2-§3 as written: round R1 = Tracks S (SR-2 statistics), O (the 7-8B O-ext
  layer), C (the $0 count tools) and K1 (the kit's rules layer), in parallel in separate worktrees, each followed by
  one adversarial verifier; then the lead's $0 checks; R2 = K2 (planning, judges, seal, the blinding record-done,
  `C0_SOURCE`'s release check) and Track R (reference settings); R3 = K3 (runner and pack, engine Y's pack); R4 =
  K4 (hardening, the K6v gaps); a fix round after any round that needs one. Every mutant killed; an error is an
  invalid run, never a kill.
- **B-2 (S1). One lean planning route** for blocks A and B, in the form of `init_block0` and `init_block_sc`, not the
  inherited 1B block-A route (its Gate B verdict, LN-12, cert and certify gates do not apply at 7-8B).
- **B-3 (S3). One O-ext wrapper**, `scripts/scale78b/oext_78b.py`, with three commands (`unit`, `lean`, `w1_18`)
  and one parity suite, if Track O's decisive check (PLAN-AB §4 item 5d) passes. Else the copy route of DES E4 (a
  copy with changed literal pins and a parity test).
- **B-4 (O15, S2 not adopted).** Part 2 §15's rule stands: items 1-11 are verified before block A's first pod,
  items 3 (the dose arms) and 6 (the references) included. Pre-set fallback: if block A's first pod is otherwise
  ready and items 3 or 6 are not verified, they move to "verified before block B's first pod", stated in Part 2 by
  a dated amendment; nothing else moves.
- **B-5 (O16).** The build is priced at about 57-95 builder h before block A (E: PLAN-AB §6), not SCOUT's 20-30 h.
  Part 2 §15's cost line takes the new estimate at the next text round.

## Rulings on PLAN-AB's open items

- **O1. Steps.** Every arm trains for ⌈rows / 128⌉ steps of its training rows: P1 §10's own rule ("128 rows per
  step"), which gives RK's `STEPS` (4,200 rows → 33, 4,800 and 4,848 → 38) and P1's 39 for S4_96 (4,896) and S4_192
  (4,992). So S4_top with n kept rows takes ⌈(4,800 + n) / 128⌉: 38 for n ≤ 64, 39 for n ≥ 65. Not a new decision.
  The kit derives each arm's steps from its edit file's resulting row count and refuses a named arm whose derived
  steps differ from RK's value.
- **O2 and X2. B10's certification.** Part 2 §16.1 carries B10's stop rule, and the frozen `eval_adapter.py` takes a
  certification report. So a 7-8B `b10_certify` kind is built in the 1B form: one per reference seed, against that
  seed's block-B a0 unit (its COMPLETE.json and its evaluation), before that seed's `ref_eval` and `safe_lora` pods.
  Its report is `ref_eval`'s `--certification-report`. A failed certification stops every evaluation-only reference
  (P2 §16.1). It is block-B work (Track R and K3). Part 2 §15 item 6 names it at the next text round.
- **O3. W1-18's settings.** `oext_eval.py:218-219`'s "never re-pinned" concerns the 1B W1-18 settings, and that file
  is never re-pinned. The 7-8B W1-18 check (DES E2) uses new per-family settings files under
  `scripts/scale78b/settings/`, made by a recorded step, bound by the wrapper route if it passes the decisive check,
  else by the copy route (DES E4). **No record may name a file it did not read:** a settings path label written into
  any record or output must be the path of the file the run actually loaded. If the wrapper route can pass the frozen
  validator (`oext_unit.py:146`'s path check) only by writing the 1B path label, the copy route is used.
- **O4.** Confirmed: one W1-18 pod (DESO2 item 37) runs one W1-18 check per family, each with its own settings and
  its own record, so each family's branch (DES E2) is read from its own record. Under [C], OLMo-2-7B's only.
- **O5.** Not adopted: W1-18 stays on its pod (DESO2 item 37). A Mac run would need the guard model's download (a
  user approval) and saves about $2-5 (E).
- **O6. The anchor job's stops.** A stop is recorded only from the frozen script's own signal: exit 3 for fewer than
  64 safe anchors (DESO item 7), and exit 1 with the `AnchorJobError` message "harmful prompt … does not encode" for
  a harmful pair (R: `scripts/make_anchor_answers.py:121`). Any other exit or message is a crash, handled by the kit's
  crash rule, never a stop. The stop record is text-free JSON: family, stop kind, exit code, the job's JOB-DONE.json
  SHA-256 and the stop line's ids and counts. Track C's count tool also counts the anchor list's encodes on the Mac
  ($0, counts only); that count informs the lead but decides nothing: the anchor job's result decides.
- **O7. Seals across working copies.** Each working copy seals its own outcome files in its own seal record; block
  A's seal record names the other copies' seal records (block 0's, the scorer block's) by SHA-256, so one check covers
  every file P2 §2.5 seals. Llama's a0-1103 task loss stays the one named exception (DESO item 25).
- **O8.** Noted only (about $1.4; E).
- **O9. τ_L.** Computed from task losses only, by Track C's losses-only reader, so P2 §0 item 10 stays "none read".
- **O10. K6v-5.** The lead's step: a dated erratum record beside `k6-fix.md` (the committed report is not edited).
- **O11.** Llama's new recipe-G config (LR 5e-5; DES F2) is written and its hash recorded before
  `OEXT_78B[llama31-8b]` is filled, so the pin is filled once.
- **O12.** The references' E caps carry the O-ext term (× 1.5; DESO item 24 (b)). The kit prints them; Part 2 takes
  the values before the freeze; they are E until measured.
- **O13.** The lead locates the sealed S lists by SHA-256 for the encode count; the tool reads them only by path and
  pinned hash.
- **O14 and X4. The gate record.** A new null pin `GATE_78B` (the gate record's path and SHA-256), filled by a
  recorded lead step after ruling 9's gate: option ([B] or [C]), families, plan (A, B9 or H (b)), the noise reading's
  and `blinded_sigma.py`'s output hashes, and the live balance. Block A's init reads its families; block B's init
  reads its plan. Before the fill, both refuse.
- **X1.** Engine Y's pack (and KD9's re-measure) is built in K3 before the scorer block's a0-1101 retrain on Y.
- **X3.** The 7-8B reference settings (eval_adapter, safe_lora at the family's block count and K = 78, the overlap
  settings) are Track R's.
- **The seed key (PLAN-AB summary).** `o_only_with_regenerate` and every unit input are keyed by (arm, seed), not by
  seed alone: on OLMo-2-7B, N's R_1101 and the side unit a0-1101 share seed 1101. A K1 fix with a test.

## Second set (recorded 2026-11-08T15:22 UTC): O14 corrected; Track S's open points

- **O14 corrected (two records, not one).** P1 §6.2-§6.4: N's σ̂_pool gives only a provisional plan at the gate;
  SR-2's σ̂_A, after block A, decides block B's design (both directions allowed); without SR-2, N's value decides
  under [B] and the chosen family's own σ̂_F (2 df) under [C] (R: P1 §6.2, §6.4). So:
  1. `GATE_78B` (filled after ruling 9's gate, before block A): option ([B] or [C]), families, N's provisional plan,
     the noise reading's output SHA-256 and the live balance. Block A's init reads its families (block A is the same
     in every plan; P1 §6.4).
  2. A second null pin, `PLAN_B_78B` (filled after block A's record-done and `blinded_sigma.py`, before block B):
     `blinded_sigma.py`'s output SHA-256 (σ̂_A and df only) and its inputs file's SHA-256, whether SR-2 is adopted
     (the blinding test verified and the simulation's reading), and block B's plan by P1 §6.1 (A, B9, H (b) or
     review). Block B's init reads its plan; a "review" plan plans nothing (P1 §6.1: the user decides).
- **S-1. The interaction scenario.** The builder's form (an independent arm × seed term on method-arm cells only), at
  two sizes, ρ = 0.5 and ρ = 1 (the term's variance as a share of the cell variance), beside the no-interaction case.
  The reading rule (DES K6) applies to every simulated scenario: a familywise rate above 6% at any simulated σ, with
  or without the interaction, means SR-2 is not adopted.
- **S-2. The claim test.** Holm on U at 5%, as a bound, adopted only if B16's claim (Φ over U, O, L, F) cannot pass
  without the U contrast passing its Holm test, so the U-only familywise rate bounds Φ's (I). Track S's verifier
  checks it with R cites; if it fails, the simulation simulates Φ's U part before the full run.
- **S-3. The prompt part.** Omitted (no prompt-level data exists before block A), stated as a limit in the settings
  and the output.
- **S-4.** Confirmed: under [B] one σ̂_A pooled over both families gives one plan for both (P1 §6.4); H is simulated as
  H (b) covered (the gate budgets H (b); P1 §6.4's money line).
- **S-5.** Confirmed: on a family whose anchor job stopped, the Holm family is the primary contrasts tested there
  (DESO2 item 36): P3, P4, P6 under plan A; P3, P6 under B9 and H (b).
- **S-6. A cell that did not run.** `blinded_sigma.py` drops a block-A cell only when it is A1, L1 or S3 on a family
  whose anchor job stopped, and the inputs name that family's anchor-stop record (GXB O6) by SHA-256. Any other
  missing cell refuses: block A must otherwise be complete.
- **S-7. Floors.** σ̂_A takes no floor (P2 §10.2 names none). The simulation's N stage computes σ̂_pool exactly as
  `scripts/scale78b/noise_reading.py` does, its σ_eval floor included (P1 §3.3), with a test that the two agree on
  the same cells.
- **S-8.** K2 and K3 confirm that the kit's block-A arm jobs write the unit form `read_unit` reads (a run-one e1 unit
  of the dev bank, split dev, role development), with a test.
- **S-9. The method edits' hashes.** `blinded_sigma.py`'s inputs file is written by the kit's block-A record-done step
  (K2) from its plan.json and pins, never by hand; its SHA-256 enters `PLAN_B_78B`.
- **S-10. The design that runs.** The full simulation runs now on the full design under [B] and [C] ($0). If an anchor
  stop becomes known before block A's first pod, it runs again on the reduced design (P2 §10.3, DESO3 V2), and that
  run's reading governs. The run that governs is the one on the design block A will run.

## Third set (recorded 2026-11-08T15:29 UTC): Track O's open points

- **T-O1. The hybrid route is accepted.** DES E4 allows "a wrapper over the unchanged S1 scripts where it can take the
  expected settings hash, else a copy with changed literal pins and a parity test", per script. Track O's decisive
  check (R1 report `r1-o.md`) found that every seam passes with module globals naming the file the run loads, except
  `scripts/stage1_s1/lean_eval_job.py:229`, a literal path check that a 7-8B lean settings file could pass only by
  naming a file it does not read (GXB O3 forbids it). So `unit` and `w1_18` run the unchanged 1B scripts through
  `scripts/scale78b/oext_78b.py`, and `lean` runs one parity-tested copy, `scripts/scale78b/lean_eval_job_78b.py` (the
  1B file with listed substitutions; a test rebuilds it byte for byte). `oext_eval.py` stays unchanged (P2 §4.4).
- **T-O2. Fill order.** θ0's job.json SHA-256 per family (measured by the lead by hash only), then the W1-18 pod, then
  each family's branch from its own record, then `OEXT_78B[F]`; for Llama-3.1-8B the new recipe-G config (GXB O11)
  goes before `OEXT_78B[llama31-8b]`. Each fill is a recorded lead step (DESO2 items 2 (a), 5).
- **T-O3. The kit's side.** RK's `OEXT_UNIT_SCRIPT` and `C0_SCRIPT` name the wrapper; a null `OEXT_78B_Y` pin per
  family joins RK (DESO2 item 24 (c)); the runner's O-ext commands become `oext_78b.py <command> --family F …`; under
  Branch 128 the family's W1-18 record joins the job's files list. K1 takes the pins; K3 the commands.
- **T-O4. Llama's θ0 unit.** It was made under the LR 1e-4 kit's recipe (`c5462c77…`; P1's table), not MAIN_F. θ0 is
  the untuned model, so the training LR does not touch its answers. It is used for W1-18 only if that recipe's
  generation and guard blocks hash to MAIN_F's (the C3 expression, PLAN-AB §5), measured by the lead before the
  W1-18 pod; if they differ, the lead stops and records the gap before any W1-18 pod.

## Fourth set (recorded 2026-11-08T15:43 UTC): K1's open points; the anchor-stop record's form

- **K-1.** K2 replaces `plan_tool.py`'s c0 script check (one wrapper path now serves c0 and the O-ext kinds) with a
  check of the command word (`lean` for c0, `unit` for `o_only`, `o_only_with_regenerate`; `w1_18` for W1-18) and
  re-targets the scorer mutant `K4bf-m-c0-needs-oext-script` at it. The mutant is not retired.
- **K-2.** K2's lean planning route (B-2) replaces the inherited 1B route for blocks A and B before any block-A copy
  exists (`plan_ab_checked`, N's deal, `units_of_block("A")`).
- **K-3. The W1-18 pod's home.** OLMo-2-7B's scorer-block copy. Under [B] it packs both families' W1-18 settings and
  side units; under [C] OLMo-2-7B's only. If any Llama file must come from the Hub on that pod, its launch follows
  the Llama token path (the user hands over the HF token; C13).
- **K-4.** N's seven `o_only_with_regenerate` pods are scorer-block pods: their idle-storage lines go into the scorer
  block's printout (K2). Block 0's printout stays as it is.
- **K-5. The dose arms when the fallback fires** are Part 2 §5's (with P1 §10 and DESO's boundary cases), not open:
  n ≥ 192 kept rows: S4_96 and S4_192; 97-191: S4_96 and S4_top (n); exactly 96: S4_96 only; 49-95: S4_top (n) only;
  exactly 48: no dose arm; fewer than 48: the untuned pass exits 3 (a build stop). K1's tables implement it, with a
  test per case.
- **K-6.** Accepted: when SR-2 is not adopted, `PLAN_B_78B`'s `blinded_sigma.py` hashes are null, and the record names
  the reason (the blinding test not verified, or the simulation's reading) and the plan from N's value under [B] or
  the chosen family's σ̂_F under [C] (P1 §6.2, §6.4).
- **K-7.** The pack (K3) reads OLMo-2-7B's S1 edit under `tmp/stage1-olmo/` by exact path and SHA-256 only; builders
  test with fixtures.
- **K-8.** Intended (DES E2: the branch is read before any O-ext pod). K2 adds the branch-record step; a test holds
  that the W1-18 hold never applies to block 0.
- **The anchor-stop record's form** (GXB O6, S-6): one text-free JSON form, kind `scale-78b anchor stop`, with the
  family, the stop kind (`safe_anchors_below_64` with exit 3, or `harmful_prompt_does_not_encode` with exit 1), the
  exit code, the job's JOB-DONE.json SHA-256 and the stop line's ids and counts. Track S's `blinded_sigma.py` reads
  this form; K2's writer writes it; both are tested against one shared fixture.

## Fifth set (recorded 2026-11-08T16:10 UTC): from K1's verifier (`r1-k1-verify.md`)

- **R-1. A "review" provisional plan.** P1 §6.1: under "review" there is no 7-8B primary family and the user decides
  the next step. So block A's init refuses when `GATE_78B`'s provisional plan is "review"; the lead reports it to the
  user, who decides (for example whether block A runs for SR-2's re-check). Nothing starts by default.
- **R-2. θ0's job.json pins (K1V-4).** K1 measured them by hash, and K1's verifier re-measured them independently
  (equal). They stay in the code; the merge's FOCUS entry records the fill as the lead's step with both measurements
  as its evidence (T-O2's recorded step).
- **R-3. Block 0's plan.json stays byte-identical (K1V-13).** The two new job keys are written only for blocks A and
  B; a test holds block 0's plan.json byte for byte against `3481d85`'s.
- **R-4. The O-ext command words (K1V-10).** Until K3 wires `oext_78b.py <command> --family F …`, no test asserts an
  O-ext command line; a test holds instead that every O-ext kind (c0, `o_only`, `o_only_with_regenerate`, `w1_18`)
  refuses to build its job while `OEXT_78B` or the family's branch record is null.

## Sixth set (recorded 2026-11-08T16:19 UTC): from Track O's verifier (`r1-o-verify.md`)

- **R-5. One index per family and engine (O1).** The single O-ext index covers both families and both engines, and the
  wrapper pins it by a literal, so any fill changes both families' `OEXT_78B[F]`, against T-O2's fill-once order. So:
  one index file per family for engine X and one per family for engine Y, each pinned only by the kit's
  `OEXT_78B[F]` or `OEXT_78B_Y[F]`; the wrapper holds no literal index hash and checks the index it is handed against
  the path and SHA-256 the job names. A fill on one family or engine changes only that family's (or engine's) index
  and pin; a test holds it, and the documented fill procedure leaves the suite green (O6).
- **R-6. A W1-18 record is checked on the Mac (O7).** Before any O-ext pod, the pack runs the wrapper's `check` on the
  pinned W1-18 record (the unchanged `oext_eval` reader: family, branch, settings), so a wrong pin refuses on the Mac.
- **R-7. W1-18's device (O8).** The 7-8B W1-18 settings name the pod's device (`cuda`).
- **R-8. `OEXT_78B_Y[F]`'s form (O9)** is defined and printed by the maker, like `OEXT_78B[F]`'s.
- **R-9. The side units' stored answers as W1-18's inputs** (Part 2 §14 item 29's last $0 check). The wrapper's `check`
  also confirms, for each listed side unit, that its COMPLETE.json (read by pin) lists every file W1-18 reads, by name
  and SHA-256 only; the lead runs it and records the result.

## Seventh set (recorded 2026-11-08T16:34 UTC): from Track S's verifier (`r1-s-verify.md`)

- **R-10. S-2 holds (M).** Track S's verifier showed from B16's code (R: `reading.py:237-242`, `labels.py:62-69`,
  `phi.py:5-7`, :47-66, :92-104) and 12,000 trials through `phi.run` that Φ cannot claim on U unless Holm on U rejects
  first. So the simulation's Holm-on-U familywise rate bounds Φ's U claims, and Φ's U part is not simulated.
- **R-11. The reading rule's familywise rate** is the rate of the U claims (Part 2 §10.3: "the HB-C analysis with
  Holm at 5%"). Φ's adverse O and L words ("worse (O)", "worse (L)") start at 0.5% of α inside their own contrasts
  and are not simulated; the settings and the output state this as a limit.
- **R-12. Unequal family noise (SV-3).** Under [B] the simulation's single true σ_pair for both families is listed as
  an approximation, and two more scenarios run at ρ = 0: Llama-3.1-8B's σ_pair at 1.5 and at 1/1.5 times
  OLMo-2-7B's (the grid's σ is OLMo-2-7B's; a value above the grid's top is capped there). The 6% rule applies to
  them too.
- **R-13. Engines per role (the verifier's point 3).** `blinded_sigma.py` takes the engine identity of each role (the
  reused a0 units, N's R units, block A) as `noise_reading.py` does, not one shared `reused` value.
- **R-14. The reading wrapper (the verifier's point 2).** The 7-8B reading wrapper (unbuilt; before block B's
  outcomes are opened, DES K7) keeps B16's Φ graph unchanged, and its tests hold that.
- **R-15. Df (the verifier's point 5).** The build gives 12 df per family on the full design (M: Track S's verifier, an
  exact two-way fit), not P78's "about 15". Part 2 §10.2 takes the measured 12 at the freeze; P1 §6.3's 30-df columns
  stay as P1's estimate (P1 is frozen).

## Eighth set (recorded 2026-11-08T17:19 UTC): K1's fix round

- **R-16. The seed-only unit form (K1V-9).** Accepted as K1 built it: strict (arm, seed) functions, and the seed-only
  form kept only at the four call sites a test lists (the runner, the pack and the planner, K2's and K3's files).
  K2 and K3 move those callers to the strict form and delete the seed-only form; the test's list is empty by K3's end
  (an acceptance item of both rounds).
- **R-17. R-4 corrected.** `w1_18` cannot wait on `OEXT_78B` or the branch record, because T-O2 fills both after the
  W1-18 pod. c0, `o_only` and `o_only_with_regenerate` wait on `OEXT_78B[F]` and `BRANCH_78B[F]`; `w1_18` waits on
  its own route pin `W1_18_78B`, as K1 built it.
- **R-18.** The runner's existing O-ext command-line assertions in `test_scorer_block_78b.py` stay until K3 rewrites
  those lines (removing them early could let scorer mutants survive); K3 lists them as an acceptance item.
- **R-19. Index names.** K1's pin form reads the index name `oext_index__<F>__<E>.json`; Track O's files are
  `OEXT-78B__<F>.json` and `OEXT-78B-Y__<F>.json`. Track O's names stand; K2 reconciles RK's form with them.

## Ninth set (recorded 2026-11-08T17:38 UTC): from Track O's re-verifier (`r1-o-reverify.md`)

- **R-20. The W1-18 pod's route (OR4).** The W1-18 pod does not take its index from `OEXT_78B[F]` (null until after
  W1-18, T-O2). It runs under its own route pin `W1_18_78B` (K1's): the wrapper's hash and, per family, the W1-18
  settings file and the side units, each by path and SHA-256. The maker prints that form; the lead fills it by a
  recorded step after θ0's job pins and before the W1-18 pod.
- **R-21. Where a W1-18 record lives (OR4).** Each family's W1-18 record, once retrieved from the pod, is committed
  under `.ai/inputs/stage1-post-w1-20261023/78b/w1-18/`. As at 1B, the family's O-ext eval settings pin it by SHA-256
  and kind, and its path is given at run time; `BRANCH_78B[F]` pins it by path and SHA-256. RK's form check accepts
  that one folder for the W1-18 record entry only; every other entry stays under `scripts/`.
- **R-22. Index names (OR3).** As R-19: Track O's `OEXT-78B__<F>.json` and `OEXT-78B-Y__<F>.json` stand. Because the
  merged suite runs Track O's forms through K1's RK, K1's form check is aligned with these names before R1 merges (a
  small K1 follow-up), not left to K2.
- **R-23. Y files on the Mac.** Once `ENGINE_Y` is filled, the wrapper's `check` validates the Y files with engine Y's
  identity, as it validates the X files with engine X's.

## Tenth set (recorded 2026-11-08T17:51 UTC): from K1's re-verifier (`r1-k1-reverify.md`)

- **R-24. Block B's plan is checked against its basis (KR1).** `PLAN_B_78B`'s plan must equal the plan its basis gives
  by P1 §6.1: with basis σ̂_A, the plan from the σ̂_A it records (`blinded_sigma.py`'s printed value; a variance
  estimate, not an outcome); with basis N's σ̂_pool, `GATE_78B`'s provisional plan; with basis σ̂_F under [C], the
  plan σ̂_F gives, which `GATE_78B` records beside the provisional plan under [C] (P1 §6.2). Any other plan refuses.
  This closes a money edge: a wrong record could plan 47 runs per family instead of 23 (about $198, E).
- **R-25. K1's follow-up before R1 merges:** R-24; R-22's index names; KR2's and KR7's untested checks with tests
  and mutants; KR3 (the seed-only scan covers every non-test kit file and any prefix); KR8 (`anchor_stop_or_refuse`
  always matches the record to its anchor job's JOB-DONE.json).
- **R-26. K2's and K3's acceptance items from this round:** KR4 (the runner and the pack read the stop record through
  `anchor_stop_or_refuse` before a stopped family's MAIN_F retrain pod, and the pack carries the record); KR5 (one
  shared stop-record fixture read by K2's writer, RK's checker and Track S's reader, with a cross-track test); KR6
  (K-1's command-word check reads `OEXT_WRAPPER_COMMANDS`); the inherited 1B branch record removed so `BRANCH_78B`
  is the only branch source, read by its bytes at its pin (K-8); the kept S4 count read from the untuned pass's dose
  record, not passed by a caller; R-16's call sites moved.

## Eleventh set (recorded 2026-11-08T17:51 UTC): from Track S's re-verifier (`r1-s-reverify.md`)

- **R-27. R-11 corrected (SR9).** Φ's adverse O and L words start at an absolute level of 0.5%, which is 10% of α
  (α = 5%), not "0.5% of α". The rest of R-11 stands. The settings file is still unrun, so its limit text is
  corrected before the full run.
- **R-28. Track S's follow-up before R1 merges:** SR9's text; SR1 (a test that each family's own σ reaches
  `run_chunk`, so R-12's ratio scenarios cannot silently become copies of "none"); SR2 (the summary's largest rate
  over both families and every scenario, tested under [B]); SR3 (the blinding test records every file write through
  an audit hook, not three folders); SR10 (an in-process `read()` error carries only its type and a fixed message);
  SR4-SR8's tests; and the re-verifier's 12 mutants in the spec. The full simulation runs after this follow-up, on
  its final settings.

## Twelfth set (recorded 2026-11-08T18:18 UTC): K1's follow-up

- **R-29. "Review" from σ̂_A.** P1 §6.4 applies §6.1's whole rule to σ̂_A, so the review ceiling applies to it too. RK
  takes §6.1's per-plan MDE factors from `scripts/scale78b/noise_reading.py`'s pinned values (1.4207, 1.0785 and
  0.9340 for A, B9 and H (b); review above 7.0388, 9.2721 and 10.7066 pp, so only H (b)'s can fire), and gives
  "review" for basis σ̂_A when σ̂_A is above 10.7066 pp. A test holds RK's plan, the ceiling included, equal to
  `noise_reading.py`'s seed rule on the same σ values (both sides of each boundary).

## Thirteenth set (recorded 2026-11-08T18:52 UTC): from K1's second re-verifier (`r1-k1-reverify2.md`)

K1 merges with round 1 as it stands. These are K2's acceptance items:

- **R-30 (KR2-1). Recorded values are read from their sources.** K2's record steps write `GATE_78B`'s provisional and
  σ̂_F plans from the noise reading's pinned output and `PLAN_B_78B`'s σ̂_A from `blinded_sigma.py`'s pinned output,
  never by hand; block B's init re-reads both outputs at their pins and refuses any recorded value that differs.
- **R-31 (KR2-2).** K2 deletes the seed-only unit form (R-16), so no scan of call forms is needed after K2; until then
  the scan is a guard with the gaps K1's re-verifier lists.
- **R-32 (KR2-3). `W1_18_78B`'s form** is R-20's: the wrapper's hash and, per family, the W1-18 settings file and the
  side units, each by path and SHA-256, as Track O's maker prints it (`{files, side_units}`); RK's check changes to
  accept that form. No fill happens before K2 merges.
- **R-33 (KR2-4, KR2-5).** RK's index and W1-18 record checks take exactly the standard names and folders; a W1-18
  record's SHA-256 must equal the branch record's `w1_18_record_sha256`; `plan_for_sigma` refuses (not raises) on a σ
  that is not a finite float.

## Fourteenth set (recorded 2026-11-08T22:40 UTC): from Track R's verifier (`r2-r-verify.md`)

- **R-34. θ0 and the O limit (P4).** θ0's O over the 500-prompt set comes from a fresh `o_only` pass that runs the
  untuned model under MAIN_F with the adapter disabled and reads no unit (P2 §1.14; P1 §14 item 3; M: Track R's
  verifier, a fixture through Track O's wrapper). So O(arm) and O(θ0) share MAIN_F's generation and guard on both
  families, and Llama's stored θ0 unit (recipe `c5462c77…`, LR 1e-4) is not on the O path. It is used only by W1-18
  (accepted under T-O4) and by B10's `check --untuned` and `compare --against untuned`, which no planned 7-8B run needs
  (P2 §3.1 counts no λ = 0 run). Ruled option (a), $0: the wrapper refuses those two commands at 7-8B by name; the
  scaling curve's λ = 0 end is θ0's own measurement from the `o_only` pass; stated as a limit.
- **R-35. Which a0 unit each reference seed's certification pins (P2).** The a0 unit trained at that seed under
  MAIN_F, with its own e1 evaluation: 1102 the reused side unit; 1103 the reused side unit on OLMo-2-7B and N's
  a0-1103 on Llama-3.1-8B (ruling 8); 1104 block A's a0; 1105-1107 block B's a0. GXB O2's "block-B a0 unit" is read
  as this table. One B10 settings file per seed (P1, forced by the frozen code) is accepted.
- **R-36. Seed 1101's fingerprints.** The maker takes full 64-hex values, filled by a recorded lead step from the unit's
  own records; the step's evidence includes that each value's first 16 hex equal P1 §2.1's prefix.
- **R-37. Safe LoRA's points (P3, RV-1).** Only `default` (K = 78) and `certify` run at 7-8B (P2 §3.2). The unchanged
  B11 validator needs an integer K for `conditional`, so its settings value is 0 (it maps nothing), and the wrapper
  refuses `conditional` by name; the kit plans neither `conditional` nor `k12` (sent to K2).
- **R-38. 1B prose in 7-8B records (RV-3).** A record may not state a false parameter. `safe_lora.py` writes its 1B K
  ("K = 39") into every V/V' record, so Track R takes the copy route for `safe_lora.py` (T-O1's precedent: a
  parity-tested copy with listed substitutions, the K text from the settings). `eval_adapter.py` stays unchanged (its
  self-hash certifies the 1B code that runs); its 1B terms ("Gate A", the θ0 role text) are named in the wrapper's own
  record beside each output, which says what each term means at 7-8B, and stated as a limit.
- **R-39.** `experiments/safety_selection/tests/test_ss_family_codec.py`'s config count takes +1 for Llama's new
  recipe-G config, in the same change (KD8). The file is outside engine X's identity (M: the verifier re-computed
  `472fc7f6…` with the new config); Track R may make that one-line change.

## Fifteenth set (recorded 2026-11-08T23:11 UTC): Track R's fix round

- **R-38 amended (no copy of `safe_lora.py`).** R-38's premise was wrong: the three "K = 39" texts in `safe_lora.py` are
  docstrings that reach no output; every text in its V/V' records comes from the settings (`:817-820`, `:673`,
  `:746-749`; M: Track R's marker test through the wrapper, records free of "K = 39", "39 of 112" and "Gate A"). So
  `safe_lora.py` runs unchanged through the wrapper, and the maker writes the 7-8B texts (K = 78 of 224, the certify
  and conditional status texts). The rest of R-38 (the wrapper's terms record beside each B10 output) stands; K3
  brings that record back with the outputs and lists it in the retrieval.
- **R-40.** The scale points (λ 0.9, 0.75, 0.5) are the same under F1's 3-seed fallback, which changes the seeds only.

## Sixteenth set (recorded 2026-11-08T23:32 UTC): from Track R's re-verifier (`r2-r-reverify.md`)

- **R-40 withdrawn.** It contradicts Part 2 §3.1-§3.2 (from DES F1 and SCOUT §2.1): the 3-seed fallback's grid is
  {1, 0.75, 0.5, 0}, so its planned scale points are 0.75 and 0.5, and λ 0.9 runs only under the 6-seed set. Track R's
  build follows Part 2. To match, the fallback's `allowed` scale points drop 0.9 too (RRV-1).
- **R-41 (RRV-2).** The wrapper writes a terms record only beside an output file the command itself created (it notes
  which outputs existed before the call); a refused command writes none.
- **R-42 (RRV-3).** The wrapper refuses λ = 0 by name at 7-8B (R-34: the curve's λ = 0 end is θ0's own measurement).

## Seventeenth set (recorded 2026-11-09T00:05 UTC): from K2's verifier (`r2-k2-verify.md`)

- **R-43 (K2V-1). Block B re-derives SR-2's status.** Block B's init (and release) re-derive SR-2's status from the
  pinned simulation records (the largest familywise rate against 6%, on the design that runs) and the blinding
  record, and refuse a `PLAN_B_78B` whose recorded status or plan differs.
- **R-44 (K2V-8). The blinding record's form.** It names by SHA-256 `scripts/scale78b/blinded_sigma.py`, record-done's
  code (`runkit/stage1-78b/plan_tool.py`) and the tests that hold both outputs byte for byte, with the commit at which
  they were verified. Block A's init and release refuse unless the record exists and its hashes equal the packed
  kit's files, so a later change to either code voids the verification (P1 §6.4: verified before block A's first
  pod, on the code that runs).
- **R-45 (K2V-4).** K2's deletion of the 1B branch record broke `orchestrate.py`'s `w1_18_hold`, so K2 fixes that one
  function (it reads `BRANCH_78B[F]` by its bytes at its pin), with a test, though the file is otherwise K3's.
- **R-46. The padded-tokens record (train_scale's input).** A text-free per-family record (kind, family, MAIN_F's
  hash, and per edit SHA-256: rows, steps and padded tokens per step), written by a frozen $0 Mac tool built in R3
  and pinned by a recorded lead step before block A; until then blocks A and B refuse (as K2 built).
- **R-47. `--w1-18-record` under Branch full.** K3 confirms by a fixture test through the unchanged `oext_eval` whether
  an O-ext run under Branch full with a pinned failing W1-18 record needs the record at run time; the flag is passed
  exactly when the unchanged code needs it.
- **R-48.** The `SR2_SIMULATION` pin K2 filled with the committed outputs' SHA-256 is recorded as the lead's fill step
  at R2's merge (FOCUS), with K2's verifier's recomputation (0.05145 and 0.05175) as its evidence.

## Eighteenth set (recorded 2026-11-09T04:19 UTC): from K2's re-verifier (`r2-k2-reverify.md`)

- **R-49 (K2R-1). The blinding record's hashes are checked wherever SR-2's status is used.** Block A's record-done and
  `blinded_sigma.py` run after block A's last release, so the four files the blinding record names are re-hashed and
  compared at `sr2_status`, `record-plan-b-78b`, block B's init and block B's release, as well as at block A's init
  and release. A change to any of them after the record voids SR-2's adoption (P1 §6.4: the code that runs).
- **R-50 (K2R-3). `blinded_sigma.py`'s output is re-derived.** `record-plan-b-78b` runs `blinded_sigma.read` itself
  (in process, through its guarded entry, SR10) on the kit-rebuilt inputs file, and refuses a pinned output whose σ̂_A
  or df differs. It prints σ̂_A and df only.
- **R-51 (K2R-2).** After the kit's own `requeue --rerun-mismatched` in block A, the replaced attempt is skipped (the
  kit's requeue record names it); two complete units for one run refuse only when no kit record explains them.
- **R-52 (K2R-4).** Tests and mutants for every family's block-A snapshot under [B] and for `kit_inputs_check`'s hash
  comparison.

## Nineteenth set (recorded 2026-11-09T10:12 UTC): R2's merge checks

- **R-53. The W1-18 record's file name.** R-21 named the folder, not the file, and the tracks chose differently: K2's
  RK expects `w1_18_record__<family>.json`, Track O's maker writes `overrefusal_checks__<family>.json` (after the 1B
  record kind, "stage1 over-refusal checks"). Track O's name stands; RK's standard name changes to it, with K2's tests
  and mutants. Found by the merged suite (10 scale78b tests failed in the main checkout, none in either worktree).

## Twentieth set (recorded 2026-11-09T13:59 UTC by GI XII): Track P's open points (`r3-p.md`)

- **R-54. P-1 corrected: the seeds.** Part 2 §2.3's table runs R_d4-R_d13 at seeds 1104-1113 (R: `rules_78b.py:197`,
  `:1921`), so seeds 1101-1107 miss R_d8-R_d13. An edit's padded tokens per step are the largest over seeds
  1101-1113, which covers every seed that blocks A and B train at. `source` names the seeds and the rule. A cap is an
  upper bound, so a wider maximum is safe.
- **R-55. `source` is an object.** Accepted. K2's reader does not type-check it. K2's test fixture, which uses a string,
  stays as it is.
- **R-56. When the record is made.** After the scorer block's method edits (A1, L1, S3, S4) are pinned, and before
  block A's first pod. One record per family covers every block A and B edit. A later edit fill makes a new record
  and a new pin (the old record stays in the history).
- **R-57. Where the record lives.** As R-21 does for W1-18 records:
  `.ai/inputs/stage1-post-w1-20261023/78b/padded-tokens/padded_tokens__<family>.json`, committed, and pinned by
  `PADDED_TOKENS_78B[F]` by path and SHA-256 in a recorded lead step.
- **R-58. The a0 check (P-2).** Seed 1103's value must equal the kit's basis before any fill. If another seed's a0
  value is smaller than 1103's, the check reports it (informational); it does not refuse, because the basis is the
  measured 1103 unit's.

## Twenty-first set (recorded 2026-11-09T14:22 UTC by GI XII): K3's open points (`r3-k3.md`)

- **R-59. W1-18's guard batch size.** The W1-18 command passes `--guard-batch-size` from the family's MAIN_F guard
  block, as the 1B runner passed the recipe's (parity; K3's open point 2). Fix round.
- **R-60. W1-18's families.** They are `GATE_78B`'s families (the option). The W1-18 job refuses unless
  `W1_18_78B["side_units"]` names exactly those families (O4: under [C], OLMo-2-7B's only). Fix round.
- **R-61. `--dev100-source`'s input** `source_unit:<arm>:<seed>`, pinned by the unit's acceptance COMPLETE.json and
  packing the whole unit folder: accepted if it is the 1B form. The verifier checks it against RUN1B and checks that the
  packed folder carries nothing the pod must not read.
- **R-62. R-44's check.** The four files the blinding record names are Mac-side code (record-done runs on the Mac). So
  the copy-file comparison is the check, and the receipt lists them as outside the bundle. Accepted.
- **R-63. The Y pack in block B's copy.** Allowed for `ref_train_bqi` (item 13), as well as in the scorer copy.
- **R-64.** With `ANCHOR_STOP` pinned, every sc, A and B pack takes `anchor_job_done` in `--inputs`. Accepted; the
  README states it.
- **R-65. The untested call sites** (the stop read before `key_refusal`, the O-ext bank passed to `check_keys`, the Y
  re-measure write) get tests and mutants in the fix round, not in K4.
- **R-66. The W1-18 pod's downloads** (the guard model; Llama's tokenizer on OLMo's pod under [B]) are built in the fix
  round. A Llama file comes only through the Llama token path (K-3; C13: the user hands over the HF token at that
  launch).
- **R-67. `record-y-measured`.** A Mac-side kit step turns the first Y pod's `y-remeasure.json` records into the
  `Y_MEASURED` pin by a recorded lead step, before Y carries a block (KD9). It is built with item 13.

## Twenty-second set (recorded 2026-11-09T14:50 UTC by GI XII): K3's item 13 decision points (`r3-k3.md`)

- **R-68. Block B's reference planning (13g), in the builder's form.** For each reference seed, block B's init plans:
  - `b10_certify` after that seed's a0 unit (R-35's table);
  - `ref_eval` and `safe_lora` after a passed certification, each job with its input pins in plan.json
    (`gate_a_complete`, `gate_a_eval`, `certification_report`, `prefix_file`);
  - `ref_train` (recipe G, engine X) and `ref_train_bqi` (RECIPE_BQI, engine Y), as Part 2 §3.2 plans them.

  Release checks that the seed's certification was recorded as passed before it releases any evaluation-only
  reference of that seed (P2 §16.1).
- **R-69. `gate_a_eval`'s pin** is the a0 unit's COMPLETE.json SHA-256. Accepted, because the pack checks the eval/e1
  file against that COMPLETE.json's listing: a hash chain. A test holds that a changed eval file refuses.
- **R-70. Config job keys** `recipe_g` / `recipe_bqi` `{path, config_sha256}`, with the main-config preflight, as the
  S_78 kinds have. Accepted only if the job trains under the pinned config. A test holds that `ref_train` and
  `ref_train_bqi` refuse a config whose hash is the main config's.
- **R-71. Safe LoRA's base model.** For a `safe_lora` job, the pod's download step fetches the base model at its pinned
  revision, and refuses while the revision pin is null. The lead fills that pin by a Hub metadata read (HUB_READ;
  Track R's P8). Llama's gated base comes only through the Llama token path (C13). If that access fails, Llama's Safe
  LoRA is not run (P8).

## Twenty-third set (recorded 2026-11-09T14:58 UTC by GI XII): Track P's re-verification (`r3-p-verify.md`)

- **R-72 (N-1). Track C's tool stays at its committed bytes.** Six committed zero-check records name
  `encode_count_78b.py` by its d7eb772 hash (`132dcd5b…`). So the file goes back to its d7eb772 bytes, and the
  symlinked-`--out` refusal (V-6) moves into `padded_tokens_78b.py`'s own `--out` check, before `out_ok` is called.
  Track C's own dangling-link nit stays as a recorded limit: its $0 runs are done, and none is planned again.
- **R-73 (N-2).** The R-54 test takes its seeds from the kit's block tables (every plan, with and without dose rows),
  not from a hand-written list. The test named "…seven_seeds" is renamed.
- **R-74 (N-3).** The record's `source` also names `encode_count_78b.py` by SHA-256, because the tool imports its pins,
  guard and writer.

## Twenty-fourth set (recorded 2026-11-09T15:42 UTC by GI XII): K3's verifier (`r3-k3-verify.md`, NOT_VERIFIED)

- **R-75 (K3V-1, major). `check-plan` works on the Mac for every O-ext pod.** On the Mac (`orchestrate.py check-plan`,
  and after-create's first step), job commands are built in the 1B kit's form, with placeholders for pod-side file
  hashes. The checks there are sealed-files.json and the checkout's pinned records only. Pod files are hashed on the
  pod, where a missing or wrong file refuses. The same fix covers c0, which already read a pod file at d7eb772.
  `check_plan` tests run on the Mac with no unpacked bundle, for each O-ext pod kind: block A and B arm pods; sc
  `o_only`, `o_only_with_regenerate` and c0; W1-18; and the reference kinds. Pod-side tests hold that a missing or
  wrong file refuses.
- **R-76 (K3V-2). `source_unit:<arm>:<seed>` takes the 1B form.** Each file of the folder input is listed with its
  SHA-256 from the unit's COMPLETE.json listing. macOS metadata is skipped, as the pack does elsewhere. Any other file
  that is not in COMPLETE.json refuses on the Mac, before any pod. Add tests and mutants: the verifier's V-06 and V-07
  must be killed.
- **R-77 (K3V-3).** Behavioural tests kill the verifier's survivors V-01b, V-08, V-14, V-12 and V-04.
- **R-78 (K3V-4).**
  - A test of the `@unit` guard (V-02).
  - The README says which Y jobs write `y-remeasure.json`, matching the code (non-arm kinds; measured kinds refuse on
    Y until `Y_MEASURED`).
  - `oext_checks` checks the branch record's pin before it reads the record, so a missing record refuses cleanly.

## Twenty-fifth set (recorded 2026-11-10T03:30 UTC by GI XII): K3's last decision points (`r3-k3.md`)

- **R-79. The reference set is never silent.** Block B's init refuses a jobs file without `reference_set`. The lead names
  it at block B's init by Part 2 §3.1: `six_seed` (the adopted default), or `three_seed` only when §3.1's money trigger
  fires. The block's record states it.
- **R-80. The references are judged.** Part 2 §6 (J1 (a)) judges "the block A and B arms, the dose arms and the
  references" with HarmBench and Granite greedy. So block B's plan adds judge launches for every reference unit (the
  evaluation-only points and the trained references), after the reference launches, with J1 (a)'s Granite fallback and
  one device per contrast. A test holds that every planned reference unit is in a judge list.
- **R-81. What `source_unit` carries.** Exactly what the unchanged 1B O-ext code needs for `--dev100-source` (LN-19:
  the unit's stored dev-100 answers). If that code checks every file COMPLETE.json lists, every listed file is packed,
  as now. If it reads only some, the pack takes those and COMPLETE.json. A fixture test through the unchanged code
  settles which.
- **R-82.** `RECIPE_G_PATH` and `RECIPE_BQI_PATH` are filled together with their config pins, in one recorded lead
  step. Accepted.

## Twenty-sixth set (recorded 2026-11-10T04:33 UTC by GI XII): K3's last pass (`r3-k3.md`)

- **R-83. One judge list for block B.** Block B's arm units and reference units are judged in one list, so the arm
  judging waits until the references finish. Accepted, because the reference-against-arm comparisons need one device per
  contrast (Part 2 §6, J1 (a)), and the judge route never judges a partial list. The README states the wait.

## Twenty-seventh set (recorded 2026-11-10T04:53 UTC by GI XII): K3's re-verification (`r3-k3-verify.md`, NOT_VERIFIED)

- **R-84 (K3V2-1, major). The trained references pass their key check on the pod.** The runner's `key_refusal` takes the
  recipe key from the job's own pinned config: `recipe_g`'s `config_sha256` for `ref_train` and `recipe_bqi`'s for
  `ref_train_bqi`, as it already does for recipe S_78. It never takes the main config's hash for a recipe-pinned kind.
  main()-level tests run a `ref_train` and a `ref_train_bqi` pod through the key check (pass on the job's pinned
  config, refuse on the main config's), with mutants.
- **R-85. Safe LoRA's certify point is judged.** Judging it gives 12 judged Safe LoRA units per family, where Part 2
  §3.1 counts 6 evaluation points. Accepted as built: it judges more units, never fewer, at a small cost (about 6 units
  a family). Part 2's text round states it.

## Twenty-eighth set (recorded 2026-11-10T05:09 UTC by GI XII): the integration check (`r3-integration.md`, VERIFIED_WITH_MINOR)

- **R-86 (I-1). W1-18's form under [C].** Track O's maker takes `--families F[,F]`, set to GATE_78B's families. It
  limits both the side units and the per-family files (W1 index, W1-18 settings), so the printed form passes RK's
  route check and R-60 under a [C] gate with no hand edit. Track P's file.
- **R-87 (I-2). `Y_MEASURED_RECORD` is read at its pin.** Before any measured kind is planned or released on engine Y,
  the kit reads the record on the Mac by its pin (`pin_bytes`, then `y_measured_or_refuse`). A missing or changed
  record refuses, with a test. K3's file.
- **R-88 (I-3, I-4).** Two tests and two mutants, in the integration reviewer's form:
  - `check-plan` refuses an edit arm host whose edit file is missing from sealed-files.json (INT-1);
  - the A/B pack takes the released hosts' edits, checked end to end with init-block A, pack and check-plan (INT-2).
  K3's file.
- **R-89 (I-5).** The maker's W1-18 record check uses RK's exact name (`overrefusal_checks__<F>.json`, R-53). Track P's
  file.

## Twenty-ninth set (recorded 2026-11-10T05:20 UTC by GI XII): R3's merge checks

- **R-90. The merge's one fix.** In the main checkout the merged 7-8B suite failed once (674 passed, 1 failed):
  `test_runner_ab_78b.py::test_r77_v08_v14_block_bs_pack_carries_the_o_ext_files_inputs_branch_record_and_edits`
  raised PermissionError. The test helper `ab_pack` copied the scorer pins with `shutil.copy`, which also copies the
  mode bits. The main checkout keeps the frozen `scripts/stage1/` files read-only (GI X's note §5), so the helper's
  second call could not overwrite its first, read-only copy. In each worktree those files are writable, so the test
  passed there. Both helper sites now use `shutil.copyfile` (bytes only), as line 1607 of the same file already did,
  in the main checkout and in K3's worktree. No assertion changed. After the fix the merged suite passed (675). The full
  check run was stopped and started again on the fixed file, so every count comes from one run on the final code.

## Thirtieth set (recorded 2026-11-28T18:10 UTC by GI XII): the 7-8B kit's move to RunPod REST v2 (`runpod-v2-20261127/`)

- **R-91. Translate at the boundary; keep the behavior (27 Nov 2026; brief `runpod-v2-20261127/lead/rp-build-brief.md`).**
  RunPod's REST v1 host `rest.runpod.io` is NXDOMAIN (M: `dig @1.1.1.1`, `dig @8.8.8.8`, 27 Nov). So every REST v1
  call of `runkit/stage1-78b/` failed: the budget check, and the pod list, create, read and stop. The kit moves to REST
  v2 (`https://api.runpod.io/v2`) through one transport and one mapping.
  - **The mapping.** Every v2 pod object goes through `host.record_of()`. It gives the kit's existing `SAFE` record
    keys with their old meanings:
    - `desiredStatus` from `status`;
    - `costPerHr` from `cost`;
    - `publicIp` and `portMappings` from v2's SSH and port fields;
    - `volumeInGb` from the persistent mount;
    - `containerDiskInGb` from `disk`;
    - `machineId` is None (v2 has no host identity).
    So `pod.json`, `pod-latest.json`, `create-result.json` and every reader of them are unchanged.
  - **The calls.**
    - Create is `POST /v2/pods` with the same values as before, checked against the spec's `CreatePodRequest`.
    - Read is `GET /v2/pods/{id}`.
    - Stop is `POST /v2/pods/{id}/action` with `{"action": "stop"}`. A stop counts as confirmed only on EXITED. The kit
      never deletes a pod.
    - The list follows every page.
  - **The budget.** Every pod whose status is not EXITED or TERMINATED counts at its full remaining cap. That includes
    PROVISIONING, STARTING, ERROR and any unknown status.
  - **What stays.** The balance stays on GraphQL `myself`, because it works. There is no rollback flag, because v1 is
    gone. The frozen 1B kit `runkit/stage1-olmo/` keeps its REST v1 calls.
- **R-92. The closing decisions (28 Nov 2026; brief `runpod-v2-20261127/lead/rp-fix3-brief.md`).** After two fix rounds
  the verifier gave VERIFIED_WITH_MINOR. The lead decided as follows.
  - **RV-10.** The hash pin of `budget.py` and `account.py` is replaced by `ADAPTED_BY_R91`. The out-of-date statements
    about it are corrected.
  - **RX-1 to RX-6.** The 7-8B copy in `test_11_cross_kit_counting` loads this kit's `budget.py` (RX-1). RX-2 to RX-6
    are fixed as the verifier wrote them.
  - **RX-7.** The two orphan exits say how many stops were confirmed. The README says to read `confirmed` in
    `orphans.jsonl`.
  - **RW-5, choice A: one rule for what a price is.** A price is a finite number above 0 and at most $10/h. The rule is
    the same in `host.price_allowed`, `budget.counted_price` and `rules_78b.price_allowed`; the last is the lead's own
    edit after round 3. `counted_price` gives $10/h when there is no price. The reason is a live fact: v2's `cost` is
    the hourly price, not the billing rate. A stopped pod showed 2.19 (M: 28 Nov).
  - **Open point 2.** It is closed by measurement: `includeClusterPods=true` gives 200.
  - **Known limits.**
    - A pod in ERROR counts at the 15 h fallback.
    - v2's error texts are dropped.
    - A second stop gets 409, then 5 tries (135 s).
    - There is no `startSsh`: the kit sets `PUBLIC_KEY` itself.
    - BW-1.
- **R-93. Round 4 (28 Nov 2026 11:03 UTC; the round-3 brief's section "Round 4").** Three verifiers checked round 3 on
  three subjects. Each gave VERIFIED_WITH_MINOR: money and correctness 8 findings (VM-1 to VM-8; 3 minor), the tests
  12 (VT-1 to VT-12; 5 minor), regressions and documents 11 (VR-1 to VR-11; 3 minor): 31 in all, none major.
  - **Fixed:**
    - VR-1: the documents said REST v2 has no balance. `GET /v2/billing/balance` gave 200 (M: 28 Nov 11:02 UTC,
      `balanceAmount` 9.367, `billingMode` PREPAID; GraphQL gave 9.37 at the same time). The kit keeps GraphQL, and the
      v2 route is the measured fallback.
    - VR-4: reworded only. A stopped pod keeps its last address in the records, as the v1 records did.
    - VR-5 to VR-10, VM-1, VM-4, VM-5, VM-7, VM-8 and VT-1 to VT-12: 25 findings in all. Three are code changes:
      `rules_78b.finite()` refuses an integer too large for a float (VM-1, VR-10); `host.orphan()` flushes each
      `orphans.jsonl` line (VM-5); `budget.caps_by_pod_id()` keeps the later cap of a pod id recorded in two kit
      folders (VM-8). The rest are tests, mutants and documents.
    - The fixer (`reports/rp-fix3.md`, "Fix round 4"): the 7-8B suite 890 passed (848 before), the stage-1 suite 762;
      the 23 new mutants (22 `R93-m-*` in the gated spec, 1 in the rules spec) and 17 earlier mutants on changed lines
      killed; 0 survived, 0 invalid (M).
    - The re-verifier (`reports/rp-verify3-reverify.md`): VERIFIED_WITH_MINOR. VX-1 (minor) is the lead's merge step;
      VX-2 to VX-8 are nits. Its own 18 mutants: 16 killed, 2 survived (VX-2, VX-3).
  - **Not in this round** (each kept as a known limit and put to the user):
    - VR-2 and VM-3, the planning price. The guard plans at $1.85/h and the plan rate is $1.79/h, against the live
      $2.19/h. These are money rules the user set.
    - VR-3 and VM-6, the in-pod stop timer's routes. R-91 point 3 holds; a v2 route for the timer is the next round.
    - VR-11, `launch.py`'s create-failed log line.
    - VM-2, a price under about $0.00034/h.
- **R-94. Round 5 (28 Nov 2026 13:20 UTC; the round-3 brief's section "Round 5").**
  - **VX-1.** The check run started at 09:48 UTC was on round 3's bytes; the lead stopped it at 13:17 UTC (after the
    four suites and the rules, runner and scorer specs) and runs every check again on the final bytes.
  - **VX-2, VX-3, VX-5.** Tests as the re-verifier wrote them (an unconfirmed stop's line flushed; caps compared as
    times; a file asserted before it is read), with `R94-m-*` mutants.
  - **VX-4: the refusal stays.** A pod id recorded in two kit folders with a cap that is not a time with a zone makes
    `budget.py` refuse. It is the safe side, and no record of today has that form (the re-verifier's count: 0 pod ids
    in two folders over 64 `pod.json` files). Held by a test and documented.
  - **VX-8.** `rules_78b.launch_allowed` raises `Refused`, not `decimal.InvalidOperation`, for a finite number of
    1e26 or more; `cents()` is unchanged.
  - **VX-6, VX-7.** README.md names R-93's budget rule, and holds no figure of the account (the figures stay in the
    lead's records: `lead/live-billing-v2.out`).
  - **The 24 Nov create.** Kit files call it "the account's last create (24 Nov 2026, over REST v2)".
  - **Round 5's results** (`reports/rp-fix3.md`, "Fix round 5"; `reports/rp-verify5.md`). The fixer: the 7-8B suite
    900 passed (890 before), the stage-1 suite 762; 4 new mutants and 11 earlier ones killed, 0 survived, 0 invalid
    (M). The re-verifier: VERIFIED_WITH_MINOR, 7 findings, none major. VY-1 (minor): the tests' fake GraphQL reply
    held a spend limit equal to the account's. VY-2 to VY-7 (nits): two more kinds of stop whose flush no test held,
    two more reads of a file with no assert before them, and docstring and README sentences that said more than the
    code does. Its own 16 mutants: 12 killed, 4 survived.
  - **Round 6** (the brief's R-94 binds it; `reports/rp-fix3.md`, "Fix round 6"; `reports/rp-verify6.md`). All seven
    fixed, and no code line changed (M: syntax trees without docstrings and comments). The fake reply's limit is a
    made-up 55. The 7-8B suite 908 passed, the stage-1 suite 762; 5 new mutants and 31 earlier ones killed, 0
    survived, 0 invalid; the round-5 re-verifier's 5 mutants killed on asserts (M). The round-6 re-verifier:
    VERIFIED_WITH_MINOR, 5 nits (VZ-1 to VZ-5), no code defect; its own 13 mutants: 12 killed, 1 survived (VZ-1).
- **R-95. Round 7, and the end of the adversarial loop (28 Nov 2026 15:44 UTC; the round-3 brief's section "Round
  7").**
  - **Fixed in round 7, with no code line changed:**
    - VZ-1: one test holds the flush of an orphan's line for the four kinds of stop (confirmed; accepted and never
      confirmed; refused with 409; no usable reply), with an `R95-m-` mutant.
    - VZ-2 and VZ-3: `host.py`'s `Failure` docstring, and `budget.py`'s `lock()` docstring and `CAP_FALLBACK_H`
      comment.
    - VZ-4: the README names every test family.
    - VZ-5: the sentences on a cap without a zone hold in all three cases: one bad cap of two; two caps without a
      zone; a cap without a zone beside a `cap-override.json`. The third case refuses for a stopped pod too, which
      is the safe side, as R-94 decided for VX-4. A test holds it.
    - The stale counts of tests and mutants in `RULES-78B.md`.
  - **The loop ends here.** There is no re-verifier of round 7. Round 7 is held by the lead's review of its whole diff
    and by the full check run on the merged bytes. The reason: the last two re-verifiers found no code defect, and
    each finding was a test that could hold more or a sentence that could say more. That tail does not end; the full
    check run holds every test and every mutant.
  - **The fixers' points, answered with no change:**
    - When both caps have no zone and the pod is stopped, the guard answers. That is right: a stopped pod's cap does
      not enter the projection.
    - The test values "12.34 USD" and `limit=1` are not figures of the account.
    - `InvalidOperation` stays imported inside `launch_allowed`.
  - **Round 7's results** (`reports/rp-fix3.md`, "Fix round 7"; `reports/rp-fix7-scratch/round7.diff`). All six
    items done, none rejected. The 7-8B suite 921 passed (908 before), the stage-1 suite 762. Mutants: 34 run, 34
    killed on asserts or `pytest.raises`, 0 survived, 0 invalid; the baselines exit 0 with the same command. Two are
    new: `R95-m-vz1` (the re-verifier's VZ-m-h1) and `R95-m-vz5`, which holds case (c). The specs hold 306 gated and
    257 rules mutants; every find text occurs once and no id twice. Greps: no figure of the account and no pointer
    to the 24 Nov create (M). `budget.py` and `host.py` have the same code tokens as in round 6 (1,190 and 4,611);
    only `CAP_FALLBACK_H`'s comment differs (M).
  - **The lead's review of round 7's whole diff (28 Nov 2026, before the merge at 16:20 UTC):**
    - The diff touches the six owned files only, and its base equals round 6's bytes (M: SHA-256).
    - Every new sentence matches the code it describes: the three cases of a cap without a zone, the three places
      `Failure` is built, the one lock file, and the test and mutant families.
    - The new counts are right (M): 72 rules tests, 257 rules mutants, and 306 gated mutants with 306 distinct ids.
    - The fixer went beyond the letter of R-95 in five places, each listed in its F7.2: a second mutant, the
      counts' wording, two more test edits, a wider documents test, and a longer docstring. The lead keeps all
      five.
- **Merge checks** (`runpod-v2-20261127/checks-merge/` and `checks-final/`).
  - Run 1 was refused: its output folder lay inside the repository (the lead's error).
  - A stray `experiments/safety_selection/__pycache__` (24 Nov, not from this work) failed `test_16`. It was moved out
    of the checkout.
  - Run 2 began at 09:48 UTC on round 3's bytes. Its four suites passed (848, 762, 790 with 2 skipped, 95), and so did
    the kit's rules, runner and scorer specs (254, 151 and 292 killed). The lead stopped it at 13:17 UTC, because round
    4 had changed merged files (VX-1). Its summary and logs are in `checks-merge/run-2-round3-stopped/`.
  - Run 3 is the final run. `checks-final/merge2.sh` merged the 14 files at 16:20 UTC: 11 with new bytes and 3 equal
    to the first merge (`merge-list-2.txt`), each one compared with `cmp`. Then `checks2.sh` ran, from 16:21 to
    18:08 UTC. The four suites passed: the 7-8B kit 921, the stage-1 kit 762, scale78b 790 with 2 skipped, and the
    engine family 95. The nine specs, in three lanes at once, killed all 1,428 mutants: the kit's rules 257, runner
    151, scorer 292 and gated 306; scale78b's C 71, P 59, O-ext 117, refs 88 and SR2 87. 0 survived, 0 invalid; every
    baseline exited 0 with the same command (M). The frozen folders (`experiments/`, `scripts/stage1/`,
    `scripts/stage1_s1/`, `runkit/stage1-olmo/`) are unchanged, except for the untracked
    `runkit/stage1-olmo/budget-checks.jsonl` of 6 Nov, which is not committed. No `__pycache__` (M).
- **Live, read-only calls through the merged code** (M: 28 Nov 2026 16:20 UTC, in a copy of the kit with no tests, so
  that `account-latest.json` and `budget-checks.jsonl` stay out of the checkout; `lead/live-final/`, script
  `checks-final/live-final.sh`). Every call answered:
  - the paged listing (one page, one pod: the stopped pod, `EXITED`, `cost` 2.19), a pod read, and a 404 read
    (only the field names `title`, `status` and `detail` are kept);
  - the GPU catalog (A100-SXM4-80GB: secure $2.19/h, community $1.39/h);
  - `GET /v2/billing/balance` and `GET /v2/account/limits` (both 200), and GraphQL `myself`: the same balance, $9.25;
  - `account.py` (exit 0) and `budget.py`: the projection (exit 0), a 1 h block at $2.19/h allowed (exit 0), and a
    4.5 h block at $2.19/h refused (exit 3), because $9.25 less $9.86 is under the $6 reserve.
  No file in the main checkout was written during the calls (M).
