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

- Deduplicate related defects and identify shared root causes.

- During subsequent reviews, verify previous corrections and identify remaining or newly introduced defects. Do not repeat resolved findings.

- Avoid speculative findings, unnecessary refactoring suggestions, and trivial stylistic comments.


### Systematic defect repair

When addressing review findings:

- Identify the underlying root cause rather than merely correcting the reported reproduction scenario.
- Inspect the complete affected state machine, behavioral contract, and relevant callers.
- Check for related defects and boundary conditions arising from the same root cause.
- Where multiple findings affect the same subsystem, implement a coherent repair rather than isolated patches.
- Add regression tests for the reported defect and closely related edge cases.
- Perform a focused self-review of the resulting changes before declaring the repair complete.
- Avoid unrelated refactoring, speculative fixes, and expansion beyond the authorized ticket scope.

The objective is to resolve the underlying defect class within one repair batch and minimize repeated review/fix cycles.