# North Tools Loader

<p align="center">
  <img src="assets/north-tools-mark.png" alt="North Tools logo" width="180">
</p>

North Tools Loader **v1.1.8** is a cross-platform Python launcher for signed software releases on Windows, Linux, macOS, and Android/Termux. It verifies release signatures with Ed25519, checks SHA-256 hashes, validates pinned Python dependencies, and blocks rollback to older signed releases. This repository contains the client source only; the release service and server-side tools are separate.

## Product video

[Watch the 30-second North Tools Loader ad](assets/north-tools-cinematic.mp4).

![North Tools Loader ad poster](assets/north-tools-cinematic-poster.jpg)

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

The loader uses the separate North Verifier Bot/service for one-time authentication and account/device approval. The bot source, hosting setup, and deployment configuration are not part of this client repository, so this repo cannot install or self-host the bot. This repo documents the client only.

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

## North suite modules

These are catalog descriptions of the wider North suite. Their implementations are server-side and are **not included** in this repository.

| Module | Description |
| --- | --- |
| North Verifier Bot | Separate Telegram authentication service for one-time codes and account/device approval. |
| Bot Host Studio | Dashboard for viewing hosted-bot status and managing service operations. |
| File Combiner | Batch utility for consolidating and organizing text files. |
| Roblox Lookup | Looks up and summarizes public Roblox profile information. |
| URL Cleaner | Normalizes and filters URL/domain entries in text. |

Local input/output files, account data, service configuration, and release-signing materials are also excluded.
Screenshots are not included: these server-side interfaces are not part of this client repository, so images here would not show the actual tools.

## Repository scope

This is the North Loader client source, not a self-hostable copy of the complete North service. No open-source license is included; all rights remain with the source owner.
