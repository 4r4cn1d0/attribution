export const meta = {
  name: 'runpod-v2-round3-reverify',
  description: 'Adversarially re-verify round 3 (R-92) of the 7-8B kit move to RunPod REST v2 through three lenses, then fix and re-verify once if needed',
  phases: [
    { title: 'Verify', detail: 'three independent verifiers: money and correctness, test adequacy, regressions and docs' },
    { title: 'Fix', detail: 'one fixer for every major or minor finding (only if any)' },
    { title: 'Re-verify', detail: 'one re-verifier of the fixes (only if a fix ran)' },
  ],
}

const B = '/private/tmp/claude-501/-Users-spiderishi-Coding-attribution--claude-worktrees-goofy-jennings-12ae35/2e006469-731b-4a21-8c98-93331af24388/scratchpad/b78'

const VERDICT = {
  type: 'object',
  properties: {
    verdict: { type: 'string', enum: ['VERIFIED', 'VERIFIED_WITH_MINOR', 'NOT_VERIFIED'] },
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string' },
          severity: { type: 'string', enum: ['major', 'minor', 'nit'] },
          where: { type: 'string' },
          what: { type: 'string' },
          evidence: { type: 'string' },
          fix: { type: 'string' },
        },
        required: ['id', 'severity', 'what', 'evidence'],
      },
    },
    checks: { type: 'string' },
    report_path: { type: 'string' },
  },
  required: ['verdict', 'findings', 'checks', 'report_path'],
}

const common = (lens, report, scratch) => `You are an adversarial verifier for the main-study lead (General Implementation XII) of "Diagnose or Retrain?". Find real defects; do not approve by default. Your lens: ${lens}.

The change under review is the 7-8B kit's move off RunPod REST v1 to REST v2 (the lead's ruling R-91) and its closing round (ruling R-92). Read first:
- the first brief ${B}/lead/rp-build-brief.md (its "Paths and rules" bind you, with the changes below);
- the round-3 brief ${B}/lead/rp-fix3-brief.md (the lead's decisions R-92 and the measured live facts of 28 Nov);
- the round-3 fixer's report ${B}/reports/rp-fix3.md;
- the last section ("Re-verification 2") of ${B}/reports/rp-verify.md: the previous verifier's findings RX-1 to RX-8, RW-5 and RV-10.
After round 3 the lead made one more change: rules_78b.price_allowed now refuses a price that is not above 0 (rules_78b.py, RULES-78B.md, one assertion in tests/test_rules_78b.py and the mutant R92-m-rules-price-not-above-zero-allowed in tests/mutation_spec_rules_78b.json; measured: that mutant killed, the 7-8B suite 848 passed).

The code: ${B}/ws-rp (detached at 5469c6a; its changes: git -C ${B}/ws-rp status and diff, read-only). The same bytes are merged into the main checkout /Users/spiderishi/Coding/attribution, where the lead's full check run is running now: never write, run or create anything in the main checkout, and expect a loaded Mac (slower runs; a timeout is an invalid run, never a kill).

Hard rules: never write in ${B}/ws-rp; make your own copies with cp -pR under your scratch folder ${scratch} and probe only there; no network (run pytest and the mutation runners under sandbox-exec -p "$SB" with SB as the first brief gives it; the Python is the first brief's PY, with -B); no pod, spend, install, download, git state change, commit, message, subagent or session; never print or save a pod's env or a token; every command in the foreground and under 10 minutes (split mutation runs into shards); run date -u in its own command before writing a time; tag claims M (measured), R (path:line), E (estimate), I (inference); a mutant is killed only by a real test failure, an error or a timeout is an invalid run, and the baseline uses the same command.

Write your report to ${report} (a skeleton first, then update it after each item). Your final answer is the structured result: verdict, every finding (id with the prefix given below, severity, where as path:line, what, evidence, fix), the checks you ran with counts in one line, and the report path.`

const lenses = [
  {
    key: 'money',
    prefix: 'VM',
    lens: 'money safety and correctness of the code as it stands (finding ids VM-1, VM-2, ...)',
    body: `Prove each point with your own probes (direct calls and fake APIs in your copy):
1. One rule for what a price is, across host.price_allowed, budget.counted_price and rules_78b.price_allowed: try None, True, False, a string, NaN, +inf, -inf, 10**400, 0, 0.0, -0.0, -0.01, 1e-12, 2.19, 10.0, 10.01. Report any disagreement, and any value that lets a pod run unpriced or counts it at $0.
2. host.create(): every exit path (the price guard with a reply cost of 0, a negative number, None or above $10; a failed reply with and without a pod found afterwards; the orphan exits). Check the records written and their order (create-intent.json before POST /pods; create-result.json; pod.json; price-guard-stop.json; orphans.jsonl), that no env value reaches any file or printout, and that every exit text is true to the stop results (stops_text with all stops confirmed, some, none, and zero pods).
3. reconcile() and orphan(): every pod of the host's name, over every page, gets one stop and one orphans.jsonl line; the name suffix moves once per orphan call; the exit text.
4. budget.projection() and budget.py check: every pod whose status is not EXITED or TERMINATED counts at its full remaining cap (or 15 h) at counted_price; the intents of every kit beside this one; caps above 15 h; cap-override.json (later, earlier, equal; the Z and +00:00 forms); a listing that fails or is not complete refuses with a non-zero exit that is not 3. account.py on a listing that is not complete.
5. The live facts in the round-3 brief against the code's assumptions: includeClusterPods=true, the pagination block {"hasNextPage": false, "nextCursor": null}, cost 2.19 on an EXITED pod with runtime null, the 404 reply's error fields. Replay exactly these shapes through a fake and check the code's result.
6. Anything else in the R-91/R-92 diff that can lose money or leave a pod running unseen.`,
  },
  {
    key: 'tests',
    prefix: 'VT',
    lens: 'test adequacy: do the tests hold every rule of R-91 and R-92 (finding ids VT-1, VT-2, ...)',
    body: `1. Write at least 15 mutants of your own on the riskiest rules. Round 3's rules come first: price > 0 in host.price_allowed and rules_78b.price_allowed; stops_text and the two orphan exits; orphan's returned list; budget.py's cap rules (the override, the caps of the kits beside this one, a cap above 15 h); intents across kits; the create intent written before the create call; a 200 reply whose body is not JSON. Then R-91's money rules: counts_as_running, counted_price, pods_listing's refusals and stop_id's confirmation. None may equal an existing mutant of the four kit specs (tests/mutation_spec_*_78b.json; compare find and replace texts).
2. Run them against the kit's whole tests folder with the kit's own runners. Use tests/run_mutants_gated_78b.py with your own spec file in your scratch folder, or tests/run_mutants_78b.py for mutants of rules_78b.py. Run the baseline first with the same command, in shards under 10 minutes. Each survivor is a finding; include its exact mutant text.
3. For every R91F3-m-* mutant (gated spec) and R92-m-* mutant (rules spec), check two things. Does it mutate what its "describes" says? Is it killed for the right reason? Run it once and read the failing test's assertion.`,
  },
  {
    key: 'regress',
    prefix: 'VR',
    lens: 'regressions, documentation and integration (finding ids VR-1, VR-2, ...)',
    body: `1. In your copy, run the 7-8B kit suite (848 expected) and the stage-1 kit's suite (762 expected) under the sandbox. Check that runkit/stage1-olmo/ has no diff against 5469c6a.
2. Check each test or record change outside the first brief's owned set: tests/test_stage1_runkit.py (ADAPTED_BY_R91 and the KITS_GLOB/LOCK_NAME check), tests/test_rules_78b.py test_11 (it now loads this kit's budget.py), tests/test_pp10_guard.py and COPY-MANIFEST.json's note. Is each change correct? Does any of them weaken a check that held before R-91 for a file other than budget.py and account.py?
3. Every reader of the kit's records outside host.py must still get the same keys and meanings: judge_units_stage1.py, plan_tool.py, backup_records_stage1.py, derive_78b_basis.py, orchestrate.py, launch.py, finisher.py, scripts/scale78b/. Check that no code anywhere reads the exit texts that changed.
4. Compare README.md, RULES-78B.md and the docstrings of host.py, budget.py and account.py against the code and the spec at ${B}/lead/rp-v2-openapi.json. Check every claim about the v2 API, the mapping table, the call table and the measured live facts, and list each false or stale sentence.
5. Run RunPod's scanner (its path is in the first brief) with --scope rest on a copy: 0 REST v1 call sites in live code is expected. List the REST v1 sites still on the 7-8B launch path outside the kit (scripts/gate_b_mac_judges/pod/podhost.py, experiments/durability/pod_timer/pod_timer.py, experiments/durability/shutdown_timer.py) with their exact lines, as known limits. They are not findings against this change.
6. Run git -C ${B}/ws-rp diff --stat and git -C ${B}/ws-rp status. A change outside the two briefs' owned files is a finding. The lead's rules_78b.py, RULES-78B.md, test_rules_78b.py and mutation_spec_rules_78b.json change is allowed.`,
  },
]

phase('Verify')
const results = await parallel(lenses.map(l => () => {
  const report = `${B}/reports/rp-verify3-${l.key}.md`
  const scratch = `${B}/reports/rp-verify3-${l.key}-scratch`
  return agent(`${common(l.lens, report, scratch)}\n\n${l.body}`,
    { label: `verifier-${l.key}`, phase: 'Verify', model: 'fable', effort: 'xhigh', agentType: 'general-purpose', schema: VERDICT })
    .then(v => (v ? { ...v, lens: l.key } : null))
}))
const verdicts = results.filter(Boolean)
const toFix = verdicts.flatMap(v => v.findings.filter(f => f.severity !== 'nit').map(f => ({ ...f, lens: v.lens })))
const nits = verdicts.flatMap(v => v.findings.filter(f => f.severity === 'nit').map(f => ({ ...f, lens: v.lens })))
log(`verdicts: ${verdicts.map(v => `${v.lens} ${v.verdict}`).join(', ')}; ${toFix.length} major or minor findings, ${nits.length} nits`)
if (verdicts.length < lenses.length) log(`only ${verdicts.length} of ${lenses.length} verifiers returned a result`)

let fix = null
let reverify = null
if (toFix.length > 0) {
  phase('Fix')
  const reports = verdicts.map(v => v.report_path).join(', ')
  fix = await agent(`You are the fixer, round 4, for the main-study lead (General Implementation XII), on the 7-8B kit's move to RunPod REST v2 (rulings R-91 and R-92). The paths, rules and owned files of the round-3 brief ${B}/lead/rp-fix3-brief.md and the first brief ${B}/lead/rp-build-brief.md bind you. You may also edit rules_78b.py's price_allowed, RULES-78B.md and tests/mutation_spec_rules_78b.json. Work in ${B}/ws-rp.

Fix every finding of severity major or minor in these verifier reports (read each finding in full there; do not rely on this list): ${reports}. Their ids: ${toFix.map(f => f.id).join(', ')}. Fix every cheap nit too: ${nits.map(f => f.id).join(', ') || 'none'}. Each fix gets a test and, for a rule, a mutant in the right spec. If you judge a finding wrong, change no code for it: write why, with evidence. Never change a rule the lead decided in R-92 without saying so.

Append a section "Fix round 4" to ${B}/reports/rp-fix3.md. For each finding id, give: the change (R: path:line), the test, the mutant, or your reason for not fixing it. Run the 7-8B suite and the stage-1 kit's suite under the network-deny sandbox, and run every mutant you added (the baseline uses the same command). No network, pod, install, download, git state change, commit, subagent or session; never write in the main checkout. End with a short summary: each id with fixed, rejected (and why) or not done; the suite counts; the mutants and their results; every changed file with its SHA-256.`,
    { label: 'fixer-4', phase: 'Fix', model: 'fable', effort: 'high', agentType: 'general-purpose' })

  phase('Re-verify')
  reverify = await agent(`${common('a re-verification of fix round 4 (finding ids VX-1, VX-2, ...)', `${B}/reports/rp-verify3-reverify.md`, `${B}/reports/rp-verify3-reverify-scratch`)}

The three verifiers' reports: ${reports}. The fixer's section "Fix round 4" in ${B}/reports/rp-fix3.md. Re-check every finding of the three reports: is it fixed, with a test and, for a rule, a mutant that is killed? Is a rejection justified? Then probe the lines the fixer changed for new defects, with at least 8 mutants of your own on those lines. Run the 7-8B suite and the stage-1 kit's suite under the sandbox.`,
    { label: 're-verifier', phase: 'Re-verify', model: 'fable', effort: 'xhigh', agentType: 'general-purpose', schema: VERDICT })
}

return { verdicts, toFix: toFix.map(f => f.id), nits: nits.map(f => f.id), fix, reverify }
