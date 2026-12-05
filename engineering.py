"""Controller-owned engineering prerequisites and current agent context."""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import urllib.parse

import orchestrator as core


RETIRED_LABEL = "codex-retired-gate"
POLICY = Path(__file__).with_name("ENGINEERING-POLICY.md")


def active_plan_path(cfg) -> Path | None:
    # Accept the old location setting without restoring its approval semantics.
    raw = getattr(cfg, "plan_path", None) or os.getenv("JIRA_PLAN_PATH") or os.getenv("REVIEW_PLAN_PATH")
    if not raw:
        return None
    path = Path(raw).expanduser()
    return path if path.is_absolute() else core.ROOT / path


def plan_index(cfg):
    path = active_plan_path(cfg)
    if path is None:
        return {}, {}
    try:
        plan = core.read_plan(path)
        core.validate_plan(plan, cfg.project)
        mapping = json.loads(path.with_name(path.stem + ".applied.json").read_text())["issues"]
        if (not isinstance(mapping, dict) or len(set(mapping.values())) != len(mapping)
                or not all(core.valid_issue_key(v, cfg) for v in mapping.values())):
            raise ValueError("Invalid or duplicate Jira keys")
        items = {i["id"]: i for epic in plan["epics"] for task in epic["tasks"]
                 for i in [task, *task.get("subtasks", [])]}
    except (OSError, KeyError, ValueError, TypeError) as exc:
        raise core.WorkerError(f"Cannot inspect active plan/mapping {path}: {exc}", "manual",
                               reason="invalid_plan_mapping") from exc
    return items, mapping


def retired_issue(cfg, issue):
    fields = issue.get("fields", {})
    if RETIRED_LABEL in fields.get("labels", []):
        return True
    items, mapping = plan_index(cfg)
    return any(key == issue.get("key") and items.get(sid, {}).get("retired")
               for sid, key in mapping.items())


def git_json(cfg, *args):
    return json.loads(core.run_command(["gh", *args], cwd=cfg.repo, timeout=90))


def repository_name(cfg):
    repository = core.run_command(
        ["gh", "repo", "view", "--json", "nameWithOwner", "--jq", ".nameWithOwner"],
        cwd=cfg.repo, timeout=90,
    )
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", repository):
        raise core.WorkerError("Invalid configured GitHub repository identity", "manual",
                               reason="invalid_repository")
    return repository


def available_revision(cfg, key, *, repository=None):
    """Require a known PR (or a uniquely integrated codex/<key> PR) in current base."""
    job = core.load_job(cfg, key)
    branch = job["branch"] if job else f"codex/{key}"
    fields = "url,headRefName,baseRefName,mergeCommit,state,mergedAt,isCrossRepository"
    if repository is None:
        repository = repository_name(cfg)
    url = job.get("pr_url") if job else None
    if url:
        if not re.fullmatch(r"https://github\.com/" + re.escape(repository) + r"/pull/[1-9][0-9]*/?", url, re.I):
            return {"available": False, "pr_url": url, "reason": "PR belongs to a different repository"}
        pr = git_json(cfg, "pr", "view", url, "--json", fields)
        if pr.get("url", "").rstrip("/").casefold() != url.rstrip("/").casefold():
            return {"available": False, "pr_url": url, "reason": "Recorded PR identity differs from GitHub"}
    else:
        candidates = git_json(cfg, "pr", "list", "--state", "merged", "--head", branch,
                              "--base", cfg.base_branch, "--limit", "2", "--json", fields)
        if len(candidates) != 1:
            return {"available": False, "reason": "No uniquely identified integrated PR for " + branch}
        pr = candidates[0]
        url = pr.get("url")
        if not isinstance(url, str) or not re.fullmatch(
                r"https://github\.com/" + re.escape(repository) + r"/pull/[1-9][0-9]*/?", url, re.I):
            return {"available": False, "pr_url": url, "reason": "Discovered PR belongs to a different repository"}
    commit = (pr.get("mergeCommit") or {}).get("oid", "")
    if (pr.get("state") != "MERGED" or not pr.get("mergedAt")
            or pr.get("baseRefName") != cfg.base_branch or pr.get("headRefName") != branch
            or pr.get("isCrossRepository") is not False
            or not re.fullmatch(r"[0-9a-f]{40}", commit)):
        return {"available": False, "pr_url": url, "reason": f"Required PR is not merged into {cfg.base_branch}"}
    # Compare to the current remote base instead of trusting a stale local ref.
    compare = git_json(cfg, "api", f"repos/{repository}/compare/{commit}...{urllib.parse.quote(cfg.base_branch, safe='')}",
                       "--jq", "{status: .status}")
    if compare.get("status") not in ("ahead", "identical"):
        return {"available": False, "pr_url": url, "revision": commit,
                "reason": f"Merge commit is absent from current {cfg.base_branch}"}
    return {"available": True, "pr_url": url, "revision": commit}


def prerequisite_context(cfg, jira, issue, *, repository=None):
    items, mapping = plan_index(cfg)
    key = issue["key"]
    stable_id = next((sid for sid, actual in mapping.items() if key == actual), None)
    item = items.get(stable_id, {})
    retired = {mapping[sid] for sid, task in items.items() if task.get("retired") and sid in mapping}
    expected = {sid: mapping.get(sid) for sid in item.get("depends_on", [])}
    errors = [f"{sid}: prerequisite has no mapped Jira issue" for sid, actual in expected.items() if not actual]
    expected_keys = {actual for actual in expected.values() if actual}
    inward, outward, unknown = set(), set(), set()
    for link in issue.get("fields", {}).get("issuelinks", []):
        typ = link.get("type", {})
        if typ.get("name", "").casefold() != "blocks":
            continue
        if link.get("inwardIssue"):
            blocker = link["inwardIssue"]["key"]
            if typ.get("inward", "").casefold() in {"is blocked by", "blocked by"}:
                inward.add(blocker)
            else:
                unknown.add(blocker)
        if link.get("outwardIssue"):
            outward.add(link["outwardIssue"]["key"])
    inward -= retired
    errors += [f"{k}: expected inward Blocks link is missing" for k in sorted(expected_keys - inward)]
    errors += [f"{k}: expected Blocks link is reversed" for k in sorted(expected_keys & outward)]
    errors += [f"{k}: unrecognized inward Blocks direction" for k in sorted(unknown - retired)]
    rows = []
    for blocker in sorted(inward | expected_keys):
        if not core.valid_issue_key(blocker, cfg):
            errors.append(f"{blocker}: prerequisite is outside the configured project")
            continue
        linked = jira.issue(blocker)
        fields = linked["fields"]
        if RETIRED_LABEL in fields.get("labels", []) and blocker not in expected_keys:
            continue
        try:
            if repository is None:
                repository = repository_name(cfg)
            evidence = available_revision(cfg, blocker, repository=repository)
        except (RuntimeError, ValueError, OSError) as exc:
            evidence = {"available": False, "reason": f"Cannot verify the required revision ({exc})"}
        if not evidence["available"]:
            errors.append(f"{blocker}: {evidence['reason']}")
        rows.append({"jira_key": blocker, "stable_ids": [sid for sid, actual in expected.items() if actual == blocker],
                     "summary": fields.get("summary", ""), "description": core.plain(fields.get("description")),
                     "status": core.issue_status(linked), **evidence})
    return {"stable_id": stable_id, "expected_links": expected, "prerequisites": rows,
            "controller_blockers": errors}


def current_context(cfg, jira, issue, *, prerequisites=None):
    fields = issue["fields"]
    description = core.plain(fields.get("description"))
    checks = prerequisites if prerequisites is not None else prerequisite_context(cfg, jira, issue)
    comments = jira.requirement_comments(issue["key"])
    for dependency in checks["prerequisites"]:
        dependency["decision_comments"] = jira.requirement_comments(dependency["jira_key"])
    known = {issue["key"], *(d["jira_key"] for d in checks["prerequisites"])}
    references = {key for line in description.splitlines() if re.search(r"\b(?:decisions?|PD\d+)\b", line, re.I)
                  for key in re.findall(r"\b" + re.escape(cfg.project) + r"-[1-9][0-9]*\b", line)}
    return {"jira_issue": {"key": issue["key"], "summary": fields.get("summary", ""),
                          "description": description, "comments": comments},
            "engineering_dependencies": checks,
            "referenced_decision_comments": {key: jira.requirement_comments(key) for key in sorted(references - known)},
            "captured_at": core.instant()}


def agent_policy() -> str:
    return POLICY.read_text(encoding="utf-8")
