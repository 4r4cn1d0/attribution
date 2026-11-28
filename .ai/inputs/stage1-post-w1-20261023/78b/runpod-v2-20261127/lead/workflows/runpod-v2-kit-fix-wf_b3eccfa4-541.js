export const meta = {
  name: 'runpod-v2-kit-fix',
  description: 'Move the 7-8B kit off retired RunPod REST v1 to REST v2: build, adversarially verify, fix until verified',
  phases: [
    { title: 'Build', detail: 'one builder in the prepared worktree ws-rp' },
    { title: 'Verify', detail: 'one adversarial verifier, then fix and re-verify rounds' },
  ],
}

const B = '/private/tmp/claude-501/-Users-spiderishi-Coding-attribution--claude-worktrees-goofy-jennings-12ae35/2e006469-731b-4a21-8c98-93331af24388/scratchpad/b78'
const BRIEF = `${B}/lead/rp-build-brief.md`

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
          fix: { type: 'string' },
        },
        required: ['id', 'severity', 'what'],
      },
    },
    suites: { type: 'string' },
    report_path: { type: 'string' },
  },
  required: ['verdict', 'findings', 'report_path'],
}

phase('Build')
const build = await agent(
  `You are the builder for the main-study lead (General Implementation XII) of "Diagnose or Retrain?". Read and follow exactly the brief at ${BRIEF}: it gives the paths, the hard rules, your owned files, the lead's ruling R-91 and the acceptance criteria. Your worktree is ${B}/ws-rp (already created at 5469c6a). Write your report to ${B}/reports/rp-build.md (skeleton first, updated after each item). No network, pod, install, agent, commit or git state change. End with a short summary: status, items done, suite and mutant counts, open points, and the report path.`,
  { label: 'builder', phase: 'Build', model: 'fable', effort: 'high', agentType: 'general-purpose' }
)

const verifyPrompt = (round) => `You are the adversarial verifier for the main-study lead (General Implementation XII). Your job is to find real defects, not to approve. Read the builder's brief at ${BRIEF} (its paths and hard rules bind you, except that you never write in any worktree: probe only in copies you make with cp -pR under ${B}/reports/rp-verify-scratch/). The work is in ${B}/ws-rp (its changes against 5469c6a: git -C ${B}/ws-rp status / diff, read-only). The builder's report: ${B}/reports/rp-build.md.${round > 0 ? ` This is re-verification round ${round}: the builder's fixes are in the report's newest "Fix round" section; your earlier findings are in ${B}/reports/rp-verify.md. Re-check each earlier finding, then probe the changed code for new defects.` : ''}

Riskiest first:
1. Money: the budget must count every non-EXITED pod (PROVISIONING, STARTING, ERROR, unknown) at its cap, and see every page of the pod list. Prove it with your own probe.
2. The create body against the spec's CreatePodRequest at ${B}/lead/rp-v2-openapi.json (resolve allOf yourself): required fields, no unknown field, same values as the v1 body (image, GPU, count, secure cloud, on-demand, disk, /workspace volume, port 22/tcp public, env, start command).
3. The record mapping: pod.json, pod-latest.json and create-result.json keep their key set and meaning, so judge_units_stage1.py, plan_tool.py, backup_records_stage1.py and the frozen tests are unaffected; the SSH address (publicIp, portMappings 22) from v2's fields per the spec.
4. Stop: the action body, the confirmation only on EXITED, never delete; refusals on non-2xx; nothing from env saved or printed.
5. Tests and mutants: write at least 10 mutants of your own on the riskiest new code and run them with the same command as the baseline (any survivor is a finding; an error is an invalid run). Run the 7-8B suite and the stage-1 kit suite under the network-deny sandbox.
6. Run RunPod's scanner (path in the brief) with --scope rest on a copy of WS.

${round > 0 ? `Append a section "Re-verification ${round}" to ${B}/reports/rp-verify.md.` : `Write your report to ${B}/reports/rp-verify.md (skeleton first).`} Your final answer is the structured result: verdict, every finding (id, severity, where as path:line, what, fix), the suite counts in one line, and the report path.`

phase('Verify')
let verdict = await agent(verifyPrompt(0), { label: 'verifier', phase: 'Verify', model: 'fable', effort: 'xhigh', agentType: 'general-purpose', schema: VERDICT })
const history = [verdict]
let round = 0
while (verdict && verdict.verdict !== 'VERIFIED' && round < 2) {
  round += 1
  const fixes = verdict.findings.filter(f => f.severity !== 'nit' || verdict.verdict === 'VERIFIED_WITH_MINOR')
  log(`round ${round}: ${verdict.verdict}, ${fixes.length} findings to fix`)
  await agent(
    `You are the builder for the main-study lead (General Implementation XII), fix round ${round}. Read and follow the brief at ${BRIEF}. The verifier's findings are in ${B}/reports/rp-verify.md (read the newest section in full; do not rely on a summary). Fix every finding of severity major and minor, and every nit that is cheap, in ${B}/ws-rp, each with a test and, for a rule, a mutant. Append a section "Fix round ${round}" to ${B}/reports/rp-build.md: for each finding id, the change (R: path:line), the test, and the final SHA-256 of every changed file. Run the 7-8B suite under the network-deny sandbox and the mutants you added. No network, pod, install, agent, commit or git state change. End with a short summary.`,
    { label: `fixer-${round}`, phase: 'Verify', model: 'fable', effort: 'high', agentType: 'general-purpose' }
  )
  verdict = await agent(verifyPrompt(round), { label: `re-verifier-${round}`, phase: 'Verify', model: 'fable', effort: 'xhigh', agentType: 'general-purpose', schema: VERDICT })
  history.push(verdict)
}
return { build_summary: build, final: verdict, rounds: round, history }