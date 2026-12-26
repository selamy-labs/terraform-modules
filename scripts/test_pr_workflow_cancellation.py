#!/usr/bin/env python3
from pathlib import Path


WORKFLOW_DIR = Path(__file__).resolve().parents[1] / ".github" / "workflows"
EXPECTED_CANCEL = "cancel-in-progress: ${{ github.event_name == 'pull_request' }}"
EXPECTED_GROUP_FALLBACK = "${{ github.event.pull_request.number || github.ref }}"
EXPECTED_RERUN_SAFE_GROUP = (
    "group: ${{ github.workflow }}-${{ github.event_name }}-${{ "
    "(github.event_name == 'pull_request' && github.run_attempt == '1') "
    "&& format('pr-first-{0}', github.event.pull_request.number) "
    "|| format('{0}-{1}-{2}', github.sha, github.run_id, github.run_attempt) }}"
)
EXPECTED_RERUN_SAFE_CANCEL = (
    "cancel-in-progress: ${{ github.event_name == 'pull_request' && github.run_attempt == '1' }}"
)
RERUN_SAFE_MERGE_GROUP_WORKFLOWS = {"ci.yml"}


def main() -> int:
    missing: list[str] = []
    workflows = sorted(WORKFLOW_DIR.glob("*.yml")) + sorted(WORKFLOW_DIR.glob("*.yaml"))

    for workflow in workflows:
        text = workflow.read_text(encoding="utf-8")
        if "pull_request:" not in text:
            continue
        if "concurrency:" not in text:
            missing.append(f"{workflow.name}: missing concurrency block")
            continue
        if workflow.name in RERUN_SAFE_MERGE_GROUP_WORKFLOWS:
            if "merge_group:" not in text:
                missing.append(f"{workflow.name}: missing merge_group trigger")
            if EXPECTED_RERUN_SAFE_GROUP not in text:
                missing.append(
                    f"{workflow.name}: concurrency group does not use rerun-safe pr-first isolation"
                )
            if EXPECTED_RERUN_SAFE_CANCEL not in text:
                missing.append(
                    f"{workflow.name}: does not limit cancellation to pull_request first attempts"
                )
            continue

        has_rerun_safe = EXPECTED_RERUN_SAFE_GROUP in text and EXPECTED_RERUN_SAFE_CANCEL in text
        if has_rerun_safe:
            continue
        if EXPECTED_GROUP_FALLBACK not in text:
            missing.append(f"{workflow.name}: concurrency group does not fall back to github.ref")
        if EXPECTED_CANCEL not in text:
            missing.append(f"{workflow.name}: does not limit cancellation to pull_request runs")

    if missing:
        for issue in missing:
            print(issue)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
