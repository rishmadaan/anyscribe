"""Tests for Instagram settings migration.

Existing users have config.yaml files with `instagram.username` (and
historically `instagram.password`). After dropping these fields in the
yt-dlp migration, those configs must still load without error.
"""

from __future__ import annotations

from anyscribe.config.settings import Settings


def test_to_dict_roundtrip_preserves_browser() -> None:
    s = Settings()
    s.instagram.browser = "chrome"
    d = s.to_dict()
    assert d["instagram"] == {"browser": "chrome"}
    s2 = Settings.from_dict(d)
    assert s2.instagram.browser == "chrome"
