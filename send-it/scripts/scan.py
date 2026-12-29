"""Print credential locations only. Run from the target repo with root-relative paths."""

import os
import subprocess
import sys

PATTERNS = {
    "GitHub token": r"(ghp_|github_pat_)[[:alnum:]_]{20,}",
    "API key": r"(^|[^[:alnum:]_])sk-(ant-|proj-)?[[:alnum:]_-]{20,}",
    "cloud key": r"AKIA[0-9A-Z]{16}",
    "messaging token": r"xox[abp]-[[:alnum:]-]{10,}",
    "private key": r"BEGIN [A-Z ]*PRIVATE KEY",
}


def scan(paths):
    if not paths:
        raise SystemExit("Specify touched paths relative to the repository root")
    files = [":(top,literal)" + path for path in paths]
    for source in ("--untracked", "--cached", "HEAD"):
        for kind, pattern in PATTERNS.items():
            cmd = ["git", "grep", "--full-name", "--no-color", "--no-column",
                   "--no-heading", "--no-break", "-HaEnz", "-e", pattern]
            cmd += [source, "--", *files]
            result = subprocess.run(cmd, capture_output=True)
            if result.returncode not in (0, 1) or result.stderr:
                raise SystemExit("Credential scan failed: " + source)
            # Only the first two fields are NUL-terminated. Discard the line as bytes.
            data = result.stdout
            pos = 0
            while pos < len(data):
                end = data.index(b"\0", pos)
                path = data[pos:end]
                if source == "HEAD":
                    path = path[len(b"HEAD:"):]
                number = end + 1
                end = data.index(b"\0", number)
                line = int(data[number:end])
                print(f"{os.fsdecode(path)!r}:{line}: {kind}")
                pos = data.index(b"\n", end) + 1


if __name__ == "__main__":
    scan(sys.argv[1:])
