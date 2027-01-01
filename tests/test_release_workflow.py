"""The release workflow publishes only after every one of its checks has passed."""

from pathlib import Path

import yaml

WORKFLOW = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "publish.yml"


def test_publish_waits_for_every_other_job():
    """A check missing from `needs` can fail while the release still goes to PyPI."""
    text = WORKFLOW.read_text(encoding="utf-8")
    jobs = yaml.safe_load(text)["jobs"]
    publish = jobs.pop("publish")
    assert sorted(publish["needs"]) == sorted(jobs)
    assert "if" not in publish  # a condition such as always() runs it past a failed check
    assert "continue-on-error" not in text  # a failed check would count as passed
