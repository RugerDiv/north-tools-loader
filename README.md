# North Tools Loader

<p align="center">
  <img src="assets/north-tools-mark.png" alt="North Tools logo" width="180">
</p>

North Tools Loader **v1.1.8** is a cross-platform Python launcher for signed software releases on Windows, Linux, macOS, and Android/Termux. It verifies release signatures with Ed25519, checks SHA-256 hashes, validates pinned Python dependencies, and blocks rollback to older signed releases. This repository contains the client source only; the release service and server-side tools are separate.

## Features

- Verifies downloaded releases with an Ed25519 digital signature and SHA-256 checksum before execution.
- Enforces response and decompressed-payload size limits.
- Rejects invalid versions and blocks signed-release rollback.
- Installs pinned `requests==2.32.3` and `flask==3.0.3` dependencies only after release verification, then checks installed package metadata and file integrity.
- Stores session, device, and anti-rollback state under `~/.north_tools`.
- Supports Windows, Linux, macOS, and Android/Termux with a compatible Python runtime and internet connection.

## Quick workflow

![Clone, run, and update the North Tools Loader client](docs/images/install-update-flow.svg)

The diagram covers this client only; server-side tools and the Verifier Bot are separate services.

## Install on Windows with VS Code

### Install prerequisites

- [Python 3.12 for Windows](https://www.python.org/downloads/windows/). In the installer, enable **Add Python to PATH**.
- [Git for Windows](https://git-scm.com/download/win).
- [Visual Studio Code](https://code.visualstudio.com/Download). The [Microsoft Python extension](https://marketplace.visualstudio.com/items?itemName=ms-python.python) is optional.

### Clone and run

Open PowerShell or VS Code's integrated terminal and run:

```powershell
git clone https://github.com/RugerDiv/north-tools-loader.git
cd north-tools-loader
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe north.py
```

To use VS Code, choose **File > Open Folder** and select `north-tools-loader`. Open **Terminal > New Terminal** and run the commands above. If you have the Microsoft Python extension, use **Python: Select Interpreter** and choose `.venv`. If the `py` launcher is unavailable, use `python -m venv .venv` and then `.venv\Scripts\python.exe north.py`.

To update later, run `git pull origin main` from the `north-tools-loader` folder.

## Install on Termux

Install Termux from its [official project](https://github.com/termux/termux-app). In Termux, install Git and Python, clone the repo, then run the client:

```sh
pkg update
pkg install git python
git clone https://github.com/RugerDiv/north-tools-loader.git
cd north-tools-loader
python -m venv .venv
source .venv/bin/activate
python north.py
```

Keep the cloned folder in Termux's home directory; shared-storage setup is not required.
When reopening Termux, activate the environment again with `cd north-tools-loader && source .venv/bin/activate`. To update later, run `git pull origin main` from the cloned folder.

## Update to the latest client

From inside the cloned `north-tools-loader` folder on Windows, VS Code's terminal, or Termux, run:

```sh
git pull origin main
```

This updates the client source. If you downloaded a ZIP instead of cloning, download and extract the latest ZIP again; `git pull` requires a clone.

## How to use the client

Run `north.py` from the cloned folder using the Windows or Termux command above. The client needs Python, `pip`, and an internet connection. It may install its pinned runtime dependencies after verifying the signed release. It then contacts the release service; authentication and account/device approval are handled there. This repository does not issue access keys or include publisher credentials.

On each run, the client fetches a signed runtime body from the release service. `git pull origin main` updates only the loader source; server-side tools and their releases are not stored in this GitHub repository.

### North Verifier Bot

The loader uses the separate North Verifier service for account authentication and device approval. It sends a short-lived, single-use code to Telegram, verifies the code, and creates a device-bound session that the loader uses to request signed releases.

The verifier also:

- Limits code requests to three per hour.
- Keeps verification codes and session tokens hashed.
- Binds approved access to one device.
- Revokes sessions when a user logs out or is suspended.
- Reviews tool access requests and records security events.
- Delivers signed loader and tool releases.
- Sends update announcements and release notices.

The verifier source, database, credentials, deployment configuration, and signing material are not included here. This repository cannot install or self-host the verifier service.

## Release trust

The client verifies that a release was signed by the embedded public key and that its bytes match the published SHA-256 digest. It then executes the verified release body in the current Python process. A valid signature confirms the publisher, not that every signed program is harmless. Only run this client when you trust the release service and signing-key owner.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| `git` is not recognized | Install Git, restart the terminal, and confirm `git --version` works. In Termux, run `pkg install git`. |
| `py` is not recognized on Windows | Try `python --version`; if Python is missing, install Python 3.12 with **Add Python to PATH** enabled, then reopen VS Code. |
| `git pull` says this is not a repository | Change directory into the cloned `north-tools-loader` folder before running `git pull origin main`. ZIP downloads do not support `git pull`. |
| Dependency installation or verification fails | Check internet access and that the virtual environment is active, then rerun the client. Do not bypass its package or signature checks. |
| Account approval is pending | Approval is controlled by the separate service; this client repository cannot approve accounts or issue keys. |

## North modules

North is a group of separate services and local tools. The loader is the signed client entry point; the modules below are **not included** in this repository.

| Module | Status | What it does |
| --- | --- | --- |
| North Verifier | Live | Telegram authentication, device approval, account access, security logs, announcements, and signed release delivery. |
| North Loader | Live | Signed client launcher, integrity checks, update handling, and anti-rollback protection. |
| [URL Cleaner](docs/tools/url-cleaner.md) | Live | Cleans, normalizes, filters, deduplicates, sorts, merges, and splits URL or credential lists locally. |
| [Roblox Lookup](docs/tools/roblox-lookup.md) | Live | Resolves public Roblox profiles and exports filtered account, social, group, badge, collectible, and avatar data. |
| [Bot Host Studio](docs/tools/bot-host-studio.md) | Live | Hosts and supervises Telegram bots, manages environment variables and databases, repairs crashes, and rolls back versions. |
| [File Combiner](docs/tools/file-combiner.md) | Live | Combines local text, CSV, log, or combo files with filtering, deduplication, sorting, shuffling, and splitting. |
| Combo & Dedupe Lab | Planned | Splits combo files, applies password policies, and removes duplicates across files. |
| Domain Intelligence | Planned | Extracts domains, groups TLDs, adds categories, and exports custom result formats. |
| Structured Log Parser | Planned | Parses large logs with reusable regex presets and exports clean structured results. |

### URL Cleaner

URL Cleaner v1.2.17 runs locally in terminal or browser mode. It supports ten output formats, URL normalization, exact or case-insensitive deduplication, garbage filtering, keyword filters, password-length rules, merged or separate output, and adjustable worker, chunk, buffer, and process-priority settings.

[Read the complete URL Cleaner documentation](docs/tools/url-cleaner.md).

### Roblox Lookup

Roblox Lookup v1.0.18 processes usernames or lists in batches. It supports format-aware pre-cleaning, six input modes, full/fast/custom enrichment presets, account and social filters, resumable background jobs, four export formats, sorting, and optional Telegram notifications.

[Read the complete Roblox Lookup documentation](docs/tools/roblox-lookup.md).

### Bot Host Studio

Bot Host Studio v1.0.14 runs on the user's machine and manages Telegram bots. It includes a live dashboard, crash watchdog, deterministic repair, optional AI-assisted repair, environment-variable management, SQLite and JSON tools, version snapshots, rollback, and background task tracking.

[Read the complete Bot Host Studio documentation](docs/tools/bot-host-studio.md).

### File Combiner

File Combiner v1.0.16 processes local text and list files. It supports recursive folder scans, six input-file ordering modes, exact or case-insensitive deduplication, include/exclude filters, line sorting or shuffling, prefix/suffix and file-header formatting, output limits, and splitting by line count or megabytes.

[Read the complete File Combiner documentation](docs/tools/file-combiner.md).

### Planned modules

Combo & Dedupe Lab, Domain Intelligence, and Structured Log Parser are catalog entries only. They are not available for download or access until the North Verifier lists them as active.

Local input/output files, account data, service configuration, private databases, and release-signing materials are excluded. Screenshots are not included because the server-side interfaces are not part of this client repository.

## Repository scope

This is the North Loader client source, not a self-hostable copy of the complete North service. No open-source license is included; all rights remain with the source owner.
