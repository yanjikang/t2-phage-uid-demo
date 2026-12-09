# T2-Phage UID Permissions Demo

A standalone reference demo inspired by T2-Phage OS. Two non-root Linux identities each read their own synthetic file and are denied access to the other's file by the kernel.

**English** | [简体中文](README.zh-CN.md)

## Run the demo

Use Docker with Linux containers and a local Python 3.12 image (`docker pull python:3.12-slim` if needed). Run from this repository in a POSIX shell:

```sh
docker run --rm --pull=never --network=none --read-only \
  --cap-drop=ALL --cap-add=CHOWN --cap-add=SETUID --cap-add=SETGID \
  --security-opt=no-new-privileges --tmpfs /tmp:rw,nosuid,nodev,noexec \
  -e PYTHONDONTWRITEBYTECODE=1 -v "$PWD:/app:ro" -w /app \
  python:3.12-slim python uid_demo.py
```

The container launcher creates two mode-0600 files in temporary storage, assigns numeric owners 10001 and 10002, and runs each read with the corresponding non-root UID/GID and no supplementary groups. It uses no host accounts, private project files, or network access. A pass is two owner reads and two kernel `EACCES` denials; any unexpected result exits nonzero.

### Windows PowerShell

From the repository folder, with Docker Desktop in Linux containers mode:

```powershell
docker run --rm --pull=never --network=none --read-only --cap-drop=ALL --cap-add=CHOWN --cap-add=SETUID --cap-add=SETGID --security-opt=no-new-privileges --tmpfs /tmp:rw,nosuid,nodev,noexec -e PYTHONDONTWRITEBYTECODE=1 -v "$((Get-Location).Path):/app:ro" -w /app python:3.12-slim python uid_demo.py
```

Verified with Docker Desktop Linux engine 29.9.2: the four owner/cross-account outcomes matched the matrix below.

### Expected output

```text
PASS: UID 10001 accessing UID 10001 fixture: read OK
PASS: UID 10001 accessing UID 10002 fixture: denied (EACCES)
PASS: UID 10002 accessing UID 10001 fixture: denied (EACCES)
PASS: UID 10002 accessing UID 10002 fixture: read OK
```

To test the actual command, replace the final `python uid_demo.py` with `python -B -m unittest -v`. The tests explicitly skip the real access matrix outside a supported container. Do not run the demo with host sudo or privileged containers. A Docker-compatible runtime must allow these two numeric identities to be switched inside the container.

## Scope

Early prototype demo (v0.1.0), not the original OS, its deployment, or a release candidate. This checks only Linux discretionary read permissions for two synthetic files. It does not certify isolation against privileged processes or validate a production security boundary. MIT licensed.

## Project stars

[View actual GitHub stargazers](https://github.com/yanjikang/t2-phage-uid-demo/stargazers)
