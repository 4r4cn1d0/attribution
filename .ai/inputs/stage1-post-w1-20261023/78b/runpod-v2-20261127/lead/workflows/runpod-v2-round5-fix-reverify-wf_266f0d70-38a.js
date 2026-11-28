export const meta = {
  name: 'runpod-v2-round5-fix-reverify',
  description: 'Fix round 5 (ruling R-94) of the 7-8B kit move to RunPod REST v2, then an adversarial re-verify; one more fix and re-check only if a real defect remains',
  phases: [
    { title: 'Fix', detail: 'one fixer applies R-94 in the working copy' },
    { title: 'Re-verify', detail: 'one adversarial re-verifier of round 5' },
    { title: 'Fix again', detail: 'only if the re-verifier finds a major or minor defect' },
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

const RULES = `Hard rules: work only where this prompt says; never write, run or create anything in the main checkout /Users/spiderishi/Coding/attribution (reading it is allowed); no network (run pytest and the mutation runners under sandbox-exec -p "$SB" with SB as the first brief gives it; the Python is the first brief's PY, always with -B and PYTHONDONTWRITEBYTECODE=1); no pod, spend, install, download, git state change, commit, message, subagent or session; never print or save a pod's env or a token; every command in the foreground and under 10 minutes (split mutation runs into shards); run date -u in its own command before writing a time; tag claims M (measured), R (path:line), E (estimate), I (inference); a mutant is killed only by a real test failure, an error or a timeout is an invalid run, and the baseline uses the same command. Never write the side project's name or any pointer to the 24 Nov create's folder, worktree, kit or host into a kit file; in kit files call it "the account's last create (24 Nov 2026, over REST v2)".`

phase('Fix')
const fix = await agent(`You are the fixer, round 5, for the main-study lead (General Implementation XII), on the 7-8B kit's move to RunPod REST v2 (rulings R-91 to R-93). Read first: the first brief ${B}/lead/rp-build-brief.md ("Paths and rules"), the round-3 brief ${B}/lead/rp-fix3-brief.md in full, and above all its last section "Round 5: the lead's decisions on the re-verifier's findings (ruling R-94)", which binds you and overrides "fix every finding" where they differ. Then read the re-verifier's report ${B}/reports/rp-verify3-reverify.md (findings VX-1 to VX-8 in full) and its probe files under ${B}/reports/rp-verify3-reverify-scratch (you may reuse its probe tests and mutant texts). The round-4 fixer's section "Fix round 4" in ${B}/reports/rp-fix3.md and its scratch ${B}/reports/rp-fix4-scratch show how the runners, the shards and the spec checks were run; reuse them.

Work in ${B}/ws-rp (detached at 5469c6a; round 4's changed files have the SHA-256 values listed in rp-fix3.md F4.6). Your owned files this round: runkit/stage1-78b/{README.md, budget.py, host.py (docstrings only), rules_78b.py (launch_allowed only), RULES-78B.md, tests/test_gated_78b.py, tests/test_rules_78b.py, tests/mutation_spec_gated_78b.json, tests/mutation_spec_rules_78b.json}. A change anywhere else is a defect.

Apply R-94's points 1 to 7. Each fix of a rule gets a test and an R94-m- mutant in the right spec. If you judge a decision wrong, do not change code for it: write why, with evidence.

${RULES}

Append a section "Fix round 5" to ${B}/reports/rp-fix3.md: for each of VX-2 to VX-8 and the lead's point 7, the change (R: path:line), the test, the mutant, or your reason. Run the 7-8B suite and the stage-1 kit's suite under the sandbox (both counts), every new mutant, and every existing mutant whose find text lies in a line you changed (the baseline with the same command); check that every find text of the four kit specs occurs exactly once; run RunPod's scanner (path in the first brief) with --scope rest on a copy (0 REST v1 call sites expected in live code); grep the kit for the account's figures (9.367, 9.37, 0.021 as account values) and for any pointer to the 24 Nov create's folder or kit. End with a short summary: each id with fixed, rejected (and why) or not done; the suite counts; the mutants and their results; every changed file with its SHA-256.`,
  { label: 'fixer-5', phase: 'Fix', model: 'fable', effort: 'high', agentType: 'general-purpose' })

phase('Re-verify')
const verifyPrompt = (round, report, scratch, prior) => `You are an adversarial re-verifier for the main-study lead (General Implementation XII) of "Diagnose or Retrain?". Find real defects; do not approve by default. Your subject: fix round ${round} of the 7-8B kit's move to RunPod REST v2 (finding ids ${round === 5 ? 'VY-1, VY-2' : 'VZ-1, VZ-2'}, ...).

Read first: the first brief ${B}/lead/rp-build-brief.md ("Paths and rules" bind you), the round-3 brief ${B}/lead/rp-fix3-brief.md with its sections "Round 4" (R-93) and "Round 5" (R-94): the lead's decisions, which you check the fix against and do not re-open; the re-verifier's report of round 4 ${B}/reports/rp-verify3-reverify.md (VX-1 to VX-8); the fixer's sections "Fix round 4" and "Fix round 5"${round === 6 ? ' and "Fix round 6"' : ''} in ${B}/reports/rp-fix3.md.${prior ? ` The previous re-verifier's findings: ${prior}.` : ''}

The code: ${B}/ws-rp (detached at 5469c6a; read-only for you: git -C ${B}/ws-rp status and diff). Make your own copy with cp -pR under your scratch folder ${scratch} and probe only there. After you, the lead merges the final bytes into the main checkout and runs every suite and every whole mutation spec; do not report that step as a finding.

${RULES}

Do this:
1. For each of VX-2 to VX-8 and R-94's point 7: is it done as R-94 decided, with a test and, for a rule, an R94-m- mutant that is killed for the right reason (read the failing assertion; a FileNotFoundError or other exception raised through the test body is VX-5's kind and is a finding)?
2. List the files changed since round 4 (compare with the SHA-256 values in rp-fix3.md F4.6). A change outside the fixer's owned set (the "Fix round 5" section names it), or a code change beyond R-94 point 5's catch in launch_allowed, is a finding.
3. Probe the lines changed in round 5 with at least 6 mutants of your own (none equal to an existing mutant of the four kit specs), with the kit's own runners and the same-command baseline; each survivor is a finding with its exact mutant text.
4. Run the 7-8B suite and the stage-1 kit's suite under the sandbox in your copy, and check that every find text of the four kit specs occurs exactly once.
5. Grep every kit file for a figure of the account (the 28 Nov balance, spend rate or limit) and for any name or path of the 24 Nov create's folder, worktree, kit or host.
6. Re-read README.md's sections "Money" and "The RunPod API" and the docstrings of host.py, budget.py and account.py against the code: list each false or stale sentence.

Write your report to ${report} (a skeleton first, then update it after each item). Your final answer is the structured result: verdict, every finding (id, severity, where as path:line, what, evidence, fix), the checks you ran with counts in one line, and the report path.`

const rv5 = await agent(verifyPrompt(5, `${B}/reports/rp-verify5.md`, `${B}/reports/rp-verify5-scratch`, null),
  { label: 're-verifier-5', phase: 'Re-verify', model: 'fable', effort: 'xhigh', agentType: 'general-purpose', schema: VERDICT })

let fix6 = null
let rv6 = null
const real = rv5 ? rv5.findings.filter(f => f.severity !== 'nit') : []
if (!rv5) log('re-verifier-5 returned no result')
else log(`re-verifier-5: ${rv5.verdict}; ${real.length} major or minor, ${rv5.findings.length - real.length} nits`)
if (rv5 && (rv5.verdict === 'NOT_VERIFIED' || real.length > 0)) {
  phase('Fix again')
  fix6 = await agent(`You are the fixer, round 6, for the main-study lead (General Implementation XII), on the 7-8B kit's move to RunPod REST v2. Everything in the round-5 fixer's brief binds you: the first brief ${B}/lead/rp-build-brief.md, the round-3 brief ${B}/lead/rp-fix3-brief.md with its sections R-93 and R-94 (they override any finding that differs), and the same owned files as round 5 (see "Fix round 5" in ${B}/reports/rp-fix3.md). Work in ${B}/ws-rp.

Fix every finding of severity major or minor in ${rv5.report_path} (ids: ${real.map(f => f.id).join(', ')}), and every cheap nit there, each with a test and, for a rule, an R94-m- mutant. If a fix conflicts with R-93 or R-94, do not make it; say why.

${RULES}

Append "Fix round 6" to ${B}/reports/rp-fix3.md with the same parts as round 5 (per id; both suites under the sandbox; every new mutant and every existing mutant whose find text lies in a changed line, with the same-command baseline; the find-text check; every changed file with its SHA-256). End with a short summary.`,
    { label: 'fixer-6', phase: 'Fix again', model: 'fable', effort: 'high', agentType: 'general-purpose' })
  rv6 = await agent(verifyPrompt(6, `${B}/reports/rp-verify6.md`, `${B}/reports/rp-verify6-scratch`, `${rv5.findings.map(f => f.id + ' (' + f.severity + ')').join(', ')} in ${rv5.report_path}; check each is fixed`),
    { label: 're-verifier-6', phase: 'Fix again', model: 'fable', effort: 'xhigh', agentType: 'general-purpose', schema: VERDICT })
}

return { fix, rv5, fix6, rv6 }