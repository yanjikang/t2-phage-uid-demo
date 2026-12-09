#!/usr/bin/env python3
"""Local-only demonstration of Linux owner-only permissions on synthetic data."""
import argparse
import errno
import os
from pathlib import Path
import subprocess
import sys
import tempfile

USERS = (10001, 10002)
PAYLOAD = "synthetic demo data\n"
PROBE = """
import errno, os, pathlib, sys
uid, name, expected, payload = sys.argv[1:]
uid = int(uid)
if (os.getuid(), os.geteuid(), os.getgid(), os.getegid(), os.getgroups()) != (uid, uid, uid, uid, []):
    raise SystemExit('unexpected identity or supplementary groups')
try:
    actual = pathlib.Path(name).read_text()
except PermissionError as error:
    if expected == 'deny' and error.errno == errno.EACCES:
        sys.exit(0)
    raise
if expected != 'allow' or actual != payload:
    raise SystemExit('unexpected read result')
"""


def allowed_environment():
    return sys.platform == "linux" and os.geteuid() == 0 and (
        Path("/.dockerenv").is_file() or Path("/run/.containerenv").is_file()
    )


def run_demo():
    with tempfile.TemporaryDirectory(prefix="t2phage-uid-", dir="/tmp") as directory:
        parent = Path(directory)
        # Search permission makes the file mode, not parent secrecy, observable.
        parent.chmod(0o711)
        for owner in USERS:
            target = parent / f"owned-by-{owner}.txt"
            with os.fdopen(os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as fixture:
                fixture.write(PAYLOAD)
                os.fchmod(fixture.fileno(), 0o600)
                os.fchown(fixture.fileno(), owner, owner)
        for reader in USERS:
            for owner in USERS:
                expected = "allow" if reader == owner else "deny"
                subprocess.run(
                    [sys.executable, "-I", "-B", "-c", PROBE, str(reader),
                     str(parent / f"owned-by-{owner}.txt"), expected, PAYLOAD],
                    check=True, user=reader, group=reader, extra_groups=[], timeout=10,
                )
                result = "read OK" if expected == "allow" else "denied (EACCES)"
                print(f"PASS: UID {reader} accessing UID {owner} fixture: {result}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    if not allowed_environment():
        parser.exit(2, "Run this demo in the documented disposable Linux container, not on the host.\n")
    try:
        run_demo()
    except (OSError, subprocess.SubprocessError) as error:
        parser.exit(1, f"Verification failed: {error}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
