"""Local test handoff for a single Git worktree."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys


def git(*args):
    return subprocess.check_output(["git", *args])


def snapshot():
    files = {}
    for raw in git("ls-files", "-z", "--cached", "--others", "--exclude-standard").split(b"\0"):
        if raw:
            p = Path(os.fsdecode(raw))
            if p.is_symlink() or p.is_dir():
                raise ValueError("Unsupported link or nested repository")
            if p.exists():
                with p.open("rb") as f:
                    files[p.as_posix()] = hashlib.file_digest(f, "sha256").hexdigest()
    return files


def main(args):
    os.chdir(os.fsdecode(git("rev-parse", "--show-toplevel").rstrip(b"\r\n")))
    record = Path(os.fsdecode(git("rev-parse", "--absolute-git-dir").rstrip(b"\r\n"))) / "relaycheck.json"
    if args == ["check"]:
        if not record.exists():
            print("UNKNOWN: run tests first")
            return 2
        old = json.loads(record.read_text())
        new = snapshot()
        changed = sorted(k for k in old.keys() | new.keys() if old.get(k) != new.get(k))
        print("STALE " + json.dumps(changed) if changed else "MATCH: last successful run")
        return int(bool(changed))
    if args[:1] != ["run"] or len(args) < 2:
        raise ValueError("Usage: relaycheck.py run COMMAND [ARGS...] | check")
    record.unlink(missing_ok=True)
    before = snapshot()
    status = subprocess.run(args[1:]).returncode
    if status:
        return status
    if snapshot() != before:
        print("Files changed during run. No result saved.")
        return 1
    record.write_text(json.dumps(before))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"Cannot verify: {error}")
