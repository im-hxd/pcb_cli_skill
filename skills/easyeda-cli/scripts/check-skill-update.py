"""Compare the installed upstream base with main once per Codex session."""
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import urllib.request


# Change only after applying an upstream update, never after a check.
BASE = "c9435a36702eaf971ada5a942b5404d9ad209000"
REPO = "easyeda/easyeda-cli-skill"


def check():
    url = f"https://api.github.com/repos/{REPO}/compare/{BASE}...main"
    request = urllib.request.Request(url, headers={"User-Agent": "easyeda-cli-skill"})
    with urllib.request.urlopen(request, timeout=5) as response:
        result = json.load(response)
    if result["base_commit"]["sha"] != BASE:
        raise ValueError("unexpected base")
    if result["status"] == "identical":
        return {"status": "current", "latest": BASE}
    if result["status"] == "ahead" and result["ahead_by"] > 0:
        latest = result["commits"][-1]["sha"]
        if re.fullmatch("[0-9a-f]{40}", latest):
            return {"status": "update_available", "latest": latest,
                    "ahead": result["ahead_by"]}
    return {"status": "unknown"}


def main():
    session = os.getenv("CODEX_SESSION_ID") or os.getenv("CODEX_THREAD_ID")
    marker = None
    if session:
        key = hashlib.sha256((BASE + session).encode()).hexdigest()
        try:
            marker = Path(tempfile.gettempdir()) / ("easyeda-cli-check-" + key)
            if marker.is_file():
                return {"status": "already_checked"}
        except OSError:
            marker = None
    try:
        result = check()
    except (OSError, ValueError, KeyError, IndexError, TypeError):
        result = {"status": "unknown"}
    if marker:
        try:
            marker.touch(mode=0o600, exist_ok=False)
        except OSError:
            pass
    return result


if __name__ == "__main__":
    print(json.dumps(dict(main(), base=BASE), separators=(",", ":")))
