# North Tools Loader

North Tools Loader **v1.1.8** is a cross-platform Python launcher for signed software releases on Windows, Linux, macOS, and Android/Termux. It verifies release signatures with Ed25519, checks SHA-256 hashes, validates pinned Python dependencies, and blocks rollback to older signed releases. This repository contains the client source only; the release service and server-side tools are separate.

## Features

- Verifies downloaded releases with an Ed25519 digital signature and SHA-256 checksum before execution.
- Enforces response and decompressed-payload size limits.
- Rejects invalid versions and blocks signed-release rollback.
- Installs pinned `requests==2.32.3` and `flask==3.0.3` dependencies only after release verification, then checks installed package metadata and file integrity.
- Stores session, device, and anti-rollback state under `~/.north_tools`.
- Supports Windows, Linux, macOS, and Android/Termux with a compatible Python runtime and internet connection.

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
py -3.12 north.py
```

To use VS Code, choose **File > Open Folder**, select `north-tools-loader`, then open **Terminal > New Terminal** and run `py -3.12 north.py`. If the `py` launcher is unavailable, try `python north.py`.

To update later, run `git pull origin main` from the `north-tools-loader` folder.

## Install on Termux

Install Termux from its [official project](https://github.com/termux/termux-app). In Termux, install Git and Python, clone the repo, then run the client:

```sh
pkg update
pkg install git python
git clone https://github.com/RugerDiv/north-tools-loader.git
cd north-tools-loader
python north.py
```

Keep the cloned folder in Termux's home directory; shared-storage setup is not required.
To update later, return to that folder with `cd north-tools-loader` and run `git pull origin main`.

## Update to the latest client

From inside the cloned `north-tools-loader` folder on Windows, VS Code's terminal, or Termux, run:

```sh
git pull origin main
```

This updates the client source. If you downloaded a ZIP instead of cloning, download and extract the latest ZIP again; `git pull` requires a clone.

## First run and access

The client needs Python, `pip`, and an internet connection. It may install its pinned runtime dependencies after verifying the signed release. Authentication and approval are handled by the service; this repository does not issue access keys or include publisher credentials.

### North Verifier Bot

The loader uses the separate North Verifier Bot/service for one-time authentication and account/device approval. The bot source, hosting setup, and deployment configuration are not part of this client repository, so this repo cannot install or self-host the bot. This repo documents the client only.

## Release trust

The client verifies that a release was signed by the embedded public key and that its bytes match the published SHA-256 digest. It then executes the verified release body in the current Python process. A valid signature confirms the publisher, not that every signed program is harmless. Only run this client when you trust the release service and signing-key owner.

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
