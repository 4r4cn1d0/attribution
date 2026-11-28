export const meta = {
  name: 'runpod-v2-round7-fix',
  description: 'Fix round 7 (ruling R-95) of the 7-8B kit move to RunPod REST v2: five nits and two stale counts, tests and wording only, no code line',
  phases: [{ title: 'Fix', detail: 'one fixer, tests and docs only' }],
}

const B = '/private/tmp/claude-501/-Users-spiderishi-Coding-attribution--claude-worktrees-goofy-jennings-12ae35/2e006469-731b-4a21-8c98-93331af24388/scratchpad/b78'

const RULES = `Hard rules: work only where this prompt says; never write, run or create anything in the main checkout /Users/spiderishi/Coding/attribution (reading it is allowed); no network (run pytest and the mutation runners under sandbox-exec -p "$SB" with SB as the first brief gives it; the Python is the first brief's PY, always with -B and PYTHONDONTWRITEBYTECODE=1); no pod, spend, install, download, git state change, commit, message, subagent or session; never print or save a pod's env or a token; every command in the foreground and under 10 minutes (split mutation runs into shards); run date -u in its own command before writing a time; tag claims M (measured), R (path:line), E (estimate), I (inference); a mutant is killed only by a real test failure, an error or a timeout is an invalid run, and the baseline uses the same command; the runner's scratch folder lies outside the source root. Never write the side project's name or any pointer to the 24 Nov create's folder, worktree, kit or host into a kit file; in kit files call it "the account's last create (24 Nov 2026, over REST v2)". In zsh, quote every glob you pass to a program (for example --include='*.py').`

phase('Fix')
const fix7 = await agent(`You are the fixer, round 7, for the main-study lead (General Implementation XII), on the 7-8B kit's move to RunPod REST v2 (rulings R-91 to R-95). Read first: the first brief ${B}/lead/rp-build-brief.md ("Paths and rules"), the round-3 brief ${B}/lead/rp-fix3-brief.md in full, and above all its last section "Round 7: the lead's decisions on the round-6 re-verifier's findings (ruling R-95)", which binds you and overrides "fix every finding" where they differ. Then read the round-6 re-verifier's report ${B}/reports/rp-verify6.md (findings VZ-1 to VZ-5 in full) and its probe files under ${B}/reports/rp-verify6-scratch (reuse its probe tests and mutant texts). The fixer's sections "Fix round 5" and "Fix round 6" in ${B}/reports/rp-fix3.md and their scratch folders ${B}/reports/rp-fix5-scratch and ${B}/reports/rp-fix6-scratch show how the runners, the shards, the spec checks, the greps, the scanner and the syntax-tree comparison were run; reuse them.

Work in ${B}/ws-rp (detached at 5469c6a; round 6's changed files have the SHA-256 values in rp-fix3.md's "Fix round 6"). Your scratch folder: ${B}/reports/rp-fix7-scratch. Your owned files this round: runkit/stage1-78b/{README.md, RULES-78B.md (R-95 item 6's counts only), budget.py (docstrings and comments only), host.py (docstrings only), tests/test_gated_78b.py, tests/mutation_spec_gated_78b.json}. A change anywhere else, or any change of a code token in budget.py or host.py, is a defect.

Apply R-95's items 1 to 6. If you judge a decision wrong, do not change anything for it: write why, with evidence. There is no re-verifier after you: the lead reads your whole diff and then runs every suite and every whole mutation spec on the merged bytes, so be exact and say plainly what you did not check.

${RULES}

Append a section "Fix round 7" (F7.0 on) to ${B}/reports/rp-fix3.md: for each of VZ-1 to VZ-5 and R-95 item 6, the change (R: path:line), the test, the mutant, or your reason. Run R-95's "Checks for round 7" in full. Save the round's whole diff against round 6's bytes as ${B}/reports/rp-fix7-scratch/round7.diff. End with a short summary: each id with fixed, rejected (and why) or not done; both suite counts; the mutants and their results; the spec check; the greps and the scanner; the syntax-tree comparison of budget.py and host.py; every changed file with its SHA-256.`,
  { label: 'fixer-7', phase: 'Fix', model: 'fable', effort: 'high', agentType: 'general-purpose' })

return { fix7 }
