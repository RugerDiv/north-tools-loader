# North Tools Loader

North Tools Loader is a cross-platform Python client for North's signed release service. This repository contains the current client source, **v1.1.8** (`north.py`); it does not contain the service backend or server-side tool modules.

## What the client does

- Verifies a downloaded release's SHA-256 digest and Ed25519 signature before using it.
- Enforces response and decompressed-payload size limits.
- Rejects invalid versions and signed releases older than the locally recorded version.
- Installs pinned runtime dependencies only after the release signature is verified, then checks the installed package metadata and file hash.
- Stores session, device, and anti-rollback state under `~/.north_tools`.
- Supports Windows, Linux, macOS, and Termux, provided a compatible Python runtime and internet connection are available.

## Run locally

Use Python 3 and run the client from a terminal:

```powershell
python north.py
```

The client needs an internet connection to contact the release service. Authentication and account approval are handled by that service; this repository does not distribute access keys or publisher credentials. Runtime dependencies are pinned in the client and may be installed by it after release verification.

## Release trust

The client verifies that a release was signed by the embedded public key and that its bytes match the published SHA-256 digest. It then executes the verified release body in the current Python process. A valid signature confirms the publisher, not that every signed program is harmless. Only run this client when you trust the release service and signing-key owner.

## North suite modules

These modules are server-side and are **not included** in this repository:

- Bot Host Studio
- File Combiner
- Roblox Lookup
- URL Cleaner

Local input/output files, account data, service configuration, and release-signing materials are also excluded.

## Repository scope

This is the North Loader client source, not a self-hostable copy of the complete North service. No open-source license is included; all rights remain with the source owner.
