# Orbit Shot engineering instructions

## Authorized scope

- Deliver a focused change for the Jira task. Read its current requirements and engineering prerequisites, and consult the applicable repository decisions.
- Choose implementation details and reasonable product defaults within scope. Record material decisions, numerical assumptions and limitations. Report unavailable engineering inputs precisely and use a suitable alternative when possible.
- Verify provenance, license, attribution and distribution rights for the actual assets used. Preserve the offline core. Paid services, live monetization, deployment and store submission retain their existing authority.
- Follow the controller’s engineering delivery policy for working checkpoints, host verification, independent AI review and repairs. Owner playtesting and Jira closure are optional follow-up.

## Requirements and verification

Use explicit product decisions in docs/requirements/decisions and the original brief for product rules. The follow-up brief, traceability matrix and decision register identify current scope and mappings. The initial brief records P0/P1 boundaries. Requirement IDs trace behavior.

- Use Flutter + Flame and retain pure Dart simulation, scoring, persistence and level validation. Reuse fixed steps, versioned YAML and documented numerical tolerances. Protect legacy saves and replays.
- Cover changed production behavior with automated checks. Include relevant input, accessibility, smaller screens and macOS mouse and keyboard cases. Run Dart formatting, Flutter analysis/tests and relevant integration checks where supported.
- Distinguish automated checks, native execution and optional playtesting. Explain updated test expectations and report unavailable checks and measurement limits.

## Git, Jira and review

- Work in the assigned worktree. The controller owns commits, pushes, PRs and Jira operations. Exclude secrets and private configuration.
- Review every affected requirement and call path. Block on demonstrated defects, unmet material requirements and relevant automated failures. Critical, high and material medium findings require repair. Advisory observations can accompany delivery.
- Leave merges into the base, deployment and Jira resolution under their existing authority.

## Review completeness

- Perform a comprehensive code review before returning a verdict.

- Do not stop after identifying the first blocking defect. Continue examining the remaining changed files, affected call paths, integration boundaries, product requirements, and regression risks.

- Report all independently actionable material findings in one review batch, ordered by severity. Do not impose an arbitrary limit on the number of findings.

- Tie every blocker to a current ticket requirement, a regression introduced by the PR, or a failing required automated check. Include a reproducible scenario and concrete impact. Treat unrelated pre-existing defects as advisory follow-up.

- During subsequent reviews, start with the repair delta, verify previous corrections, and check the acceptance paths directly affected by the changes. Account for the full PR and reuse evidence that still applies.

- Avoid speculative findings, unnecessary refactoring suggestions, and trivial stylistic comments.


### Systematic defect repair

When addressing review findings:

- Reproduce the reported failure and identify the ticket requirement or PR regression it affects. Dispute unrelated requests with evidence.
- Use the smallest complete correction within the existing design, retaining established APIs, ownership and file structure wherever they support the required behavior.
- Limit edits to files needed for the correction and explain each file's role in the repair.
- Broad refactoring, new abstractions, dependency changes and vendoring require concrete evidence that a direct correction cannot satisfy the requirement.
- Add focused regression tests for the reported failure and the acceptance paths directly affected by the patch.
- Self-review the local diff for regressions introduced by the correction and remove unrelated edits added during the repair.

The objective is to complete the current ticket with a focused, verified change.
