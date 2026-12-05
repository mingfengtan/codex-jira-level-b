"""Exercise autonomous scheduling, delivery, current context and legacy migration offline."""

from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

import engineering
import orchestrator as core
import review_worker as review
from test_review_loop import MockCfg


def issue(key, *, status="Ready", links=(), labels=("codex-ready",), description="Implement the product behavior."):
    return {"key": key, "fields": {"summary": key, "description": description,
                                  "status": {"name": status}, "labels": list(labels),
                                  "issuetype": {"name": "Task"}, "issuelinks": list(links)}}


def blocked_by(key):
    return {"type": {"name": "Blocks", "inward": "is blocked by"}, "inwardIssue": {"key": key}}


def report(*findings, verdict="changes_requested"):
    return {"verdict": verdict, "summary": "Review", "findings": list(findings),
            "coverage_gaps": [], "prior_dispositions": []}


def finding(ident, category, body="Material review finding"):
    return {"id": ident, "severity": "high", "category": category,
            "path": "src/game.txt", "line": 1, "body": body}


class EngineeringDeliveryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.cfg = MockCfg(self.root)
        self.cfg.ready_label = "codex-ready"
        self.sha = "a" * 40
        self.job = {"key": "SSG-4", "pr_url": "https://github.com/a/b/pull/12", "branch": "codex/SSG-4", "stage": "complete"}
        self.state = review.create_state(self.cfg, self.job)
        self.pr = {"state": "open", "head": {"sha": self.sha, "ref": self.job["branch"], "repo": {"full_name": "a/b"}},
                   "base": {"ref": "main"}}
        p = patch.dict(os.environ, {"AUTO_PR_INTEGRATION": "false", "REVIEW_SEPARATE_HUMAN_ACTIONS": "true",
                                    "AUTO_REVIEW_ENABLED": "false", "MAX_UNMERGED_CODING_PRS": "1",
                                    "REVIEW_REQUIRE_CI": "false", "MAX_REVIEW_TEST_REPAIRS": "5",
                                    "JIRA_PLAN_PATH": "", "REVIEW_PLAN_PATH": ""})
        p.start()
        self.addCleanup(p.stop)

    def test_actual_integrated_revision_unlocks_work_with_open_ticket(self):
        task = issue("SSG-4", links=[blocked_by("SSG-2"), blocked_by("SSG-3")])
        jira = Mock()
        jira.issue.side_effect = lambda key: issue(key, status="In Review")
        merged = {"url": "https://github.com/a/b/pull/2", "state": "MERGED", "mergedAt": "yesterday",
                  "headRefName": "codex/SSG-2", "baseRefName": "main", "mergeCommit": {"oid": self.sha},
                  "isCrossRepository": False}
        second_sha = "b" * 40
        second = {**merged, "url": "https://github.com/a/b/pull/3", "headRefName": "codex/SSG-3",
                  "mergeCommit": {"oid": second_sha}}
        with patch.object(core, "run_command", return_value="a/b") as repository, \
             patch.object(engineering, "git_json", side_effect=[
                 [merged], {"status": "ahead"}, [second], {"status": "identical"}]) as read_pr:
            status = engineering.prerequisite_context(self.cfg, jira, task)
        self.assertEqual(status["controller_blockers"], [])
        self.assertEqual([row["revision"] for row in status["prerequisites"]], [self.sha, second_sha])
        repository.assert_called_once()
        self.assertEqual(read_pr.call_count, 4)

    def test_done_or_disconnected_merge_is_not_code_availability(self):
        task = issue("SSG-4", links=[blocked_by("SSG-2")])
        jira = Mock()
        jira.issue.return_value = issue("SSG-2", status="Done")
        with patch.object(core, "run_command", return_value="a/b"), \
             patch.object(engineering, "git_json", return_value=[]):
            status = engineering.prerequisite_context(self.cfg, jira, task)
        self.assertIn("No uniquely identified integrated PR", status["controller_blockers"][0])
        merged = {"url": "https://github.com/a/b/pull/2", "state": "MERGED", "mergedAt": "yesterday",
                  "headRefName": "codex/SSG-2", "baseRefName": "main", "mergeCommit": {"oid": self.sha},
                  "isCrossRepository": False}
        with patch.object(core, "run_command", return_value="a/b"), \
             patch.object(engineering, "git_json", side_effect=[[merged], {"status": "diverged"}]):
            status = engineering.prerequisite_context(self.cfg, jira, task)
        self.assertIn("Merge commit is absent", status["controller_blockers"][0])

    def test_retired_gate_neither_schedules_nor_blocks_independent_work(self):
        old = issue("SSG-2", labels=["codex-ready", engineering.RETIRED_LABEL])
        allowed = issue("SSG-5", links=[blocked_by(old["key"])],
                        description="Implement the behavior. Earlier reviewer asked for owner approval.")
        still_open = issue(self.job["key"], status="In Review")
        jira = core.Jira(self.cfg)
        jira.ready_issues = Mock(return_value=[old, allowed])
        jira.issue = Mock(side_effect={i["key"]: i for i in [old, allowed, still_open]}.__getitem__)
        core.persist_job(self.cfg, {**core.new_job(self.cfg, still_open), **self.job})
        self.state.update(stage="passed", reviewed_sha=self.sha, delivery={"revision": self.sha})
        review.persist(self.cfg, self.state)
        with patch.object(core, "ensure_git_repo"), patch.object(core, "Jira", return_value=jira), \
             patch.object(core, "run_saved_job") as run, patch.object(core, "run_command") as remote:
            core.once(self.cfg)
        self.assertEqual(run.call_args.args[2]["key"], "SSG-5")
        remote.assert_not_called()
        with patch.object(review, "perform") as perform:
            review.review_once(self.cfg)
        perform.assert_not_called()

    def test_tick_dispatches_review_even_with_legacy_opt_out(self):
        with patch.object(sys, "argv", ["orchestrator.py", "tick", "--dry-run"]), \
             patch.object(core, "load_env"), patch.object(core.signal, "signal"), \
             patch.object(core.Config, "from_env", return_value=self.cfg), \
             patch.object(core, "once") as coding, patch.object(review, "review_once") as reviewer:
            core.main()
        coding.assert_called_once_with(self.cfg, dry_run=True, already_locked=True)
        reviewer.assert_called_once_with(self.cfg, dry_run=True, already_locked=True)

    def test_tick_previews_ready_ticket_and_skips_merged_pr_without_review_checkpoint(self):
        old = core.new_job(self.cfg, issue("SSG-2", status="Done", labels=[]))
        old.update(stage="complete", pr_url="https://github.com/a/b/pull/1")
        core.persist_job(self.cfg, old)
        ready = issue("SSG-28")
        jira = Mock()
        jira.ready_issues.return_value = [ready]
        jira.issue.return_value = ready
        jira.dependencies_satisfied.return_value = True
        output = StringIO()
        with patch.object(sys, "argv", ["orchestrator.py", "tick", "--dry-run"]), \
             patch.object(core, "load_env"), patch.object(core.signal, "signal"), \
             patch.object(core.Config, "from_env", return_value=self.cfg), \
             patch.object(core, "ensure_git_repo"), patch.object(core, "Jira", return_value=jira), \
             patch.object(review, "list_open_prs", return_value=[]) as open_prs, \
             patch.object(review, "perform") as perform, redirect_stdout(output):
            core.main()
        self.assertIn("would implement SSG-28", output.getvalue())
        self.assertIn("No review/fix work due", output.getvalue())
        self.assertNotIn("would process review for SSG-2", output.getvalue())
        self.assertIsNone(review.load_state(self.cfg, "SSG-2"))
        open_prs.assert_called_once_with(self.cfg)
        perform.assert_not_called()

    def test_review_once_skips_closed_pr_even_with_quota_pause(self):
        closed = {**self.job, "key": "SSG-2", "branch": "codex/SSG-2",
                  "pr_url": "https://github.com/a/b/pull/1"}
        checkpoint = review.create_state(self.cfg, closed)
        checkpoint.update(stage="fix", failure_kind="quota")
        review.persist(self.cfg, checkpoint)
        with patch.object(core, "all_jobs", return_value=[closed, self.job]), \
             patch.object(review, "list_open_prs", return_value=[self.state["pr_number"]]), \
             patch.object(review, "perform") as perform:
            review.review_once(self.cfg)
        self.assertEqual(perform.call_args.args[1]["key"], self.job["key"])
        self.assertEqual(review.load_state(self.cfg, closed["key"]), checkpoint)

    def test_mapping_rejects_link_direction_and_retired_dependency(self):
        old = {"id": "gate", "summary": "old", "description": "", "acceptance_criteria": [],
               "depends_on": [], "retired": True}
        producer = {**old, "id": "producer", "retired": False}
        consumer = {**producer, "id": "consumer", "depends_on": ["producer"]}
        plan = {"project": "SSG", "epics": [{"id": "epic", "summary": "E", "description": "",
                                            "tasks": [old, producer, consumer]}]}
        self.cfg.plan_path = self.root / "plan.yaml"
        core.write_plan(self.cfg.plan_path, plan)
        self.cfg.plan_path.with_suffix(".applied.json").write_text(json.dumps(
            {"issues": {"gate": "SSG-1", "producer": "SSG-2", "consumer": "SSG-4", "epic": "SSG-8"}}))
        reversed_link = {"type": {"name": "Blocks"}, "outwardIssue": {"key": "SSG-2"}}
        task = issue("SSG-4", links=[reversed_link, blocked_by("SSG-1")])
        jira = Mock()
        jira.issue.return_value = issue("SSG-2")
        with patch.object(engineering, "repository_name", return_value="a/b"), \
             patch.object(engineering, "available_revision", return_value={"available": True}):
            context = engineering.prerequisite_context(self.cfg, jira, task)
        self.assertIn("SSG-2: expected Blocks link is reversed", context["controller_blockers"])
        self.assertEqual([d["jira_key"] for d in context["prerequisites"]], ["SSG-2"])
        consumer["depends_on"] = ["gate"]
        with self.assertRaisesRegex(ValueError, "Invalid dependency"):
            core.validate_plan(plan, "SSG")

    def test_migrated_approval_only_pause_delivers_with_no_owner_evidence(self):
        human = finding("H1", "human_action", "Await owner signature")
        result = report(human)
        self.state.update(stage="awaiting_human", reviewed_sha=self.sha, result=result, review_rounds=1)
        jira = Mock()
        jira.issue.return_value = issue("SSG-4", status="In Review")
        jira.has_comment_marker.return_value = False
        receipt = {"outcome": "pass", "revision": self.sha}
        with patch.object(review, "repository_name", return_value="a/b"), \
             patch.object(review, "pr_info", return_value=self.pr), \
             patch.object(review, "pr_checks", return_value="passed") as ci, \
             patch.object(review, "agent_run") as agent, patch.object(review, "forget_worktree"), \
             patch.object(review, "delivery_host_verification", return_value=receipt), patch.object(core, "Jira", return_value=jira):
            self.assertTrue(review.migrate_review_state(self.cfg, self.state))
            self.assertEqual(self.state["stage"], "ci")
            review.perform(self.cfg, self.state)
            self.assertFalse(review.migrate_review_state(self.cfg, self.state))
        self.assertEqual(self.state["delivery"]["revision"], self.sha)
        self.assertEqual(self.state["delivery"]["automated_verification"], receipt)
        self.assertEqual(self.state["retired_findings"][0]["disposition"], "retired_by_policy")
        self.assertEqual(self.state["result"], result)
        self.assertEqual(self.state["fix_rounds"], 0)
        self.assertEqual(jira.issue.return_value["fields"]["status"]["name"], "In Review")
        jira.transition.assert_not_called()
        jira.comment.assert_called_once()
        ci.assert_called_once()
        agent.assert_not_called()

    def test_real_findings_and_host_or_ci_failures_prevent_delivery(self):
        result = report(finding("C1", "code_fix"), finding("H1", "human_action"))
        self.assertEqual(review.engineering_verdict(result), "changes_requested")
        self.assertEqual([f["id"] for f in review.repair_findings(result)], ["C1"])
        for ci, reason in (("failed", "ci_failed"), ("passed", "verification_failed")):
            with self.subTest(ci=ci):
                state = deepcopy(self.state)
                state.update(stage="ci", reviewed_sha=self.sha, result=report(verdict="pass"))
                err = core.WorkerError("Host suite failed", "manual", reason="verification_failed")
                with patch.object(review, "repository_name", return_value="a/b"), \
                     patch.object(review, "pr_info", return_value=self.pr), \
                     patch.object(review, "current_controller_blockers", return_value=[]), \
                     patch.object(review, "pr_checks", return_value=ci), \
                     patch.object(review, "ci_test_failures", return_value=[]), \
                     patch.object(review, "delivery_host_verification", side_effect=err):
                    review.perform(self.cfg, state)
                self.assertEqual(state["stage"], "manual")
                self.assertEqual(state["stop_reason"], reason)
                self.assertNotIn("delivery", state)

    def test_explicit_and_custom_terminal_jira_transitions_are_refused(self):
        jira = core.Jira(self.cfg)
        jira.call = Mock(return_value={"transitions": [{"id": "9", "to": {
            "name": "Shipped", "statusCategory": {"key": "done"}}}]})
        for target in ("Done", "Closed", "Accepted"):
            with self.assertRaisesRegex(ValueError, "cannot resolve"):
                jira.transition("SSG-4", target)
        jira.call.assert_not_called()
        with self.assertRaisesRegex(ValueError, "cannot resolve"):
            jira.transition("SSG-4", "Shipped")
        jira.call.assert_called_once_with("GET", "/issue/SSG-4/transitions")

    def test_v4_report_rejects_human_gate_and_v3_remains_readable(self):
        p = self.root / "report.json"
        result = report(finding("H1", "human_action"))
        p.write_text(json.dumps(result))
        self.assertEqual(review.load_result(p, require_v3=True), result)
        with self.assertRaisesRegex(core.WorkerError, "Invalid or incomplete"):
            review.load_result(p, require_v4=True)

    def test_unfinished_fix_preserves_worktree_reports_and_budget(self):
        def git(path, *args):
            return core.run_command(["git", "-C", str(path), *args])
        git(self.cfg.repo, "init", "-b", "main")
        git(self.cfg.repo, "config", "user.name", "Fixture")
        git(self.cfg.repo, "config", "user.email", "fixture@example.test")
        (self.cfg.repo / "tracked.txt").write_text("baseline")
        git(self.cfg.repo, "add", ".")
        git(self.cfg.repo, "commit", "-m", "Baseline")
        sha = git(self.cfg.repo, "rev-parse", "HEAD")
        worktree = review.review_dir(self.cfg) / "worktrees" / "SSG-4-fix"
        git(self.cfg.repo, "worktree", "add", "--detach", str(worktree), sha)
        paths = [worktree / "tracked.txt", worktree / "untracked-test.txt"]
        for file in paths:
            file.write_text(file.name)
        logs = review.review_dir(self.cfg) / "logs"
        logs.mkdir()
        old_context = logs / "SSG-4.review-context.json"
        old_context.write_text(json.dumps({"head_sha": sha, "description": "Prior policy"}))
        repair = logs / "SSG-4.fix-report.1.repair.1.json"
        fix = {"summary": "Partial", "dispositions": [
            {"id": "C1", "status": "blocked", "evidence": "Approved lifecycle decisions missing"}]}
        repair.write_text(json.dumps(fix))
        result = report(finding("C1", "code_fix"), finding("H1", "human_action"))
        self.state.update(stage="manual", error=f"Test repair has blocked findings; inspect {repair}",
                          reviewed_sha=sha, review_rounds=1, fix_rounds=1, test_repair_attempts=1,
                          review_completed=True, fix_completed=True, fix_contract_version=2,
                          review_contract_version=3, result=result)
        review.archive_review(self.state)["test_repair_reports"] = {"1": fix}
        self.pr["head"]["sha"] = sha
        untouched = {p: p.read_bytes() for p in [*paths, old_context, repair]}
        with patch.object(review, "repository_name", return_value="a/b"), \
             patch.object(review, "pr_info", return_value=self.pr), \
             patch.object(review, "current_controller_blockers", return_value=[]), \
             patch.object(review, "agent_run") as agent:
            with patch.dict(os.environ, {"MAX_REVIEW_TEST_REPAIRS": "1"}):
                self.assertFalse(review.migrate_review_state(self.cfg, self.state))
                self.assertEqual(self.state["test_repair_attempts"], 1)
            self.assertTrue(review.migrate_review_state(self.cfg, self.state))
            self.assertFalse(review.migrate_review_state(self.cfg, self.state))
        self.assertEqual(self.state["stage"], "fix_test_repair")
        self.assertEqual(self.state["test_repair_attempts"], 2)
        self.assertEqual(self.state["fix_rounds"], 1)
        self.assertEqual(self.state["review_rounds"], 1)
        self.assertEqual(self.state["result"], result)
        self.assertFalse(self.state["fix_completed"])
        agent.assert_not_called()
        self.assertEqual({p: p.read_bytes() for p in untouched}, untouched)
        backups = list(logs.glob("*.delivery-policy-backup.*.json"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(json.loads(backups[0].read_text())["stage"], "manual")
        completed = logs / "SSG-4.fix-report.1.repair.2.json"
        self.assertFalse(completed.exists())
        code_fix = {"id": "C1", "status": "fixed", "evidence": "Regression coverage"}
        retired = {"id": "H1", "status": "fixed", "evidence": "Former approval obligation"}
        completed.write_text(json.dumps({"summary": "Completed", "dispositions": [code_fix, retired]}))
        raw = completed.read_bytes()
        self.state.update(stage="manual", fix_completed=True, stop_reason="engineering_stop",
                          error="Fix report did not account for every blocking finding; inspect local worktree")
        with patch.object(review, "repository_name", return_value="a/b"), \
             patch.object(review, "pr_info", return_value=self.pr), \
             patch.object(review, "current_controller_blockers", return_value=[]), \
             patch.object(review, "agent_run") as agent:
            self.assertTrue(review.migrate_review_state(self.cfg, self.state))
            self.assertFalse(review.migrate_review_state(self.cfg, self.state))
        self.assertEqual(self.state["stage"], "fix_verify")
        self.assertEqual(self.state["test_repair_attempts"], 2)
        self.assertEqual(completed.read_bytes(), raw)
        self.assertEqual(self.state["review_history"][0]["test_repair_reports"]["2"]["dispositions"], [code_fix])
        self.assertEqual(self.state["retired_findings"][0]["disposition"], "retired_by_policy")
        agent.assert_not_called()

    def test_recovered_report_still_requires_every_code_disposition_and_rejects_unknown_ids(self):
        p = self.root / "repair.json"
        result = report(finding("C1", "code_fix"), finding("H1", "human_action"))
        for ids, message in ((["H1"], "missing: C1"), (["C1", "H1", "Q1"], "extra: Q1"),
                             (["C1", "C1", "H1"], "must be unique")):
            with self.subTest(ids=ids):
                p.write_text(json.dumps({"summary": "Repair", "dispositions": [
                    {"id": ident, "status": "fixed", "evidence": "Evidence"} for ident in ids]}))
                with self.assertRaisesRegex(core.WorkerError, message):
                    review.load_fix_report(p, result, retired_ids={"H1"})

    def test_actual_fix_and_test_repair_receive_fresh_jira_context(self):
        tags = {"SSG-4": "play during project lifecycle one", "SSG-23": "specific production events"}
        current = issue("SSG-4", description="Use the SSG-23 PD02 decision. Implement the lifecycle.")
        jira = Mock()
        jira.issue.return_value = current
        jira.requirement_comments.side_effect = lambda key: [{"body": tags[key]}]
        self.state.update(stage="fix", fix_rounds=1, review_rounds=1, reviewed_sha=self.sha,
                          result=report(finding("C1", "code_fix")), fix_contract_version=2)
        checkout = self.root / "fix"
        checkout.mkdir()
        logs = review.review_dir(self.cfg) / "logs"
        logs.mkdir()
        old = logs / "SSG-4.review-context.json"
        old.write_text("original retained context")
        captured = []
        def agent(cfg, state, path, prompt, role, output, schema=None):
            allowed = json.loads(schema.read_text())["properties"]["dispositions"]["items"]["properties"]["id"]
            self.assertEqual(allowed["enum"], ["C1"])
            if state["stage"] == "fix_test_repair":
                self.assertNotIn("fix-batch", prompt)
                self.assertIn("Omit retired findings", prompt)
            source = Path(re.search(r"current controller context at '([^']+)'", prompt)[1])
            captured.append(json.loads(source.read_text()))
            self.assertIn("engineering delivery", prompt)
            output.write_text(json.dumps({"summary": "Implemented",
                                         "dispositions": [{"id": "C1", "status": "fixed", "evidence": "regression test"}]}))
            state["fix_completed"] = True
        with patch.object(core, "Jira", return_value=jira), patch.object(review, "repository_name", return_value="a/b"), \
             patch.object(review, "pr_info", return_value=self.pr), patch.object(review, "begin_worktree", return_value=checkout), \
             patch.object(review, "check_fix_worktree"), patch.object(review, "gh_pages", return_value=[]), \
             patch.object(review, "agent_run", side_effect=agent), \
             patch.object(review, "verify_fix", return_value=(1, "Some tests failed: lifecycle. Actual: false", logs / "f.log")):
            review.perform(self.cfg, self.state)
            self.assertEqual(self.state["stage"], "fix_test_repair")
            tags["SSG-4"] = "new decision: playback stays muted after navigation"
            review.perform(self.cfg, self.state)
        self.assertEqual(self.state["stage"], "fix_verify")
        self.assertEqual(captured[0]["jira_issue"]["comments"][0]["body"], "play during project lifecycle one")
        self.assertNotIn("blocking_findings", captured[0])  # The fix batch already contains all blockers.
        self.assertEqual([f["id"] for f in captured[1]["blocking_findings"]], ["C1"])
        self.assertEqual(captured[1]["jira_issue"]["comments"][0]["body"], tags["SSG-4"])
        self.assertEqual(captured[1]["referenced_decision_comments"]["SSG-23"][0]["body"], tags["SSG-23"])
        self.assertIn("Some tests failed", captured[1]["verification_failure"])
        self.assertTrue(captured[1]["recent_repairs"][0]["fix_report"])
        self.assertEqual(old.read_text(), "original retained context")
