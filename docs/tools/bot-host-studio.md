# Bot Host Studio

Bot Host Studio v1.0.14 is a local Telegram bot hosting and repair dashboard for Windows, Linux, macOS, and Android/Termux.

## Purpose

The tool hosts one or more Telegram bots on the user's machine, keeps them running, exposes logs and status, manages environment variables and databases, and deploys updated versions with rollback support.

## Adding a bot

A bot can be added by:

- Uploading `.py`, `requirements.txt`, or `.zip` files
- Pointing the tool to an existing local folder
- Pointing the tool to an existing `.py` entry point

The entry point can be set manually or detected automatically.

## Dashboard

The dashboard shows:

- Running, starting, repairing, or crashed status
- Process identifiers
- Uptime
- Crash count
- Live stdout and stderr
- Background setup and repair tasks
- Available tool actions

The dashboard refreshes bot state and lets the user select a bot to inspect.

## Crash watchdog

The watchdog restarts a bot when it stops unexpectedly. It records crash state and keeps a live console for diagnosing failures.

## Advanced Auto-System

Advanced Auto-System uses deterministic local checks to:

- Discover the entry point
- Parse Python imports with the AST
- Resolve missing modules to likely PyPI packages
- Detect package conflicts
- Install missing dependencies
- Enforce UTF-8 where needed
- Retry startup until the bot runs successfully

It does not depend on an AI model for the deterministic repair path.

## AI-assisted autopilot

The optional AI-assisted deployment path can inspect a crash or version-push task and propose fixes. It runs in the background until the bot is healthy.

The AI path is limited by the verified North account tier:

| Tier | AI tasks | Deterministic Auto-System |
|---|---:|---|
| Free | 2 per day | 2 per day |
| Freemium | None | Unlimited |
| Premium | 20 per day | Unlimited |
| Admin | Unlimited | Unlimited |

## Environment-variable manager

The `.env` panel can:

- View and edit keys and values
- Mask secret values
- Add or remove variables
- Save the environment file
- Scan Python source for referenced environment keys
- Report missing keys
- Preserve the local bot's existing configuration

The user should still review every secret before saving or deploying it.

## Database panel

Bot Host Studio detects SQLite and JSON files inside the selected bot project.

For SQLite:

- Browse tables
- Run SQL queries
- Preview query results
- Export CSV
- Create a database backup

For JSON:

- Edit JSON
- Validate syntax
- Format JSON
- Save changes

## Version deployment

The deployment panel accepts:

- `.py` files
- `requirements.txt`
- `.zip` project archives

Before deployment:

- Previous files are snapshotted
- A version record is created
- The selected repair engine runs
- Startup is checked until the bot remains healthy

## Rollback

Each bot keeps version snapshots. The user can:

- View previous versions
- Select a snapshot
- Restore it
- Restart the bot

Rollback does not remove the newer snapshot; it creates a recoverable version path.

## Local storage

Bot Host Studio keeps its data under `~/.north_tools/bot_host`:

- `projects/` for hosted bot projects
- `logs/` for runtime logs
- `versions/` for snapshots
- `backups/` for database backups
- `registry.json` for bot records

## Workflow

1. Add a bot by upload or local path.
2. Confirm the entry point.
3. Start the bot.
4. Review live status and logs.
5. Use Auto-System or AI-assisted repair if startup fails.
6. Manage `.env` values.
7. Inspect or back up databases.
8. Push a new version.
9. Roll back if the new version fails.

## Privacy and safety

- Bots run locally on the user's machine.
- Environment values are masked in the interface.
- AI diagnostics are intended to receive code and error context, not `.env` secrets.
- Database backups remain local unless the user exports or uploads them elsewhere.
- A bot should be reviewed before it is given production credentials.

## Troubleshooting

| Problem | Check |
|---|---|
| The bot does not start | Review the live console and missing dependencies |
| A package conflict occurs | Use Advanced Auto-System to resolve the import-to-package mapping |
| A bot keeps crashing | Inspect the last traceback and verify the `.env` keys |
| A database is not listed | Confirm it is a `.db`, `.sqlite`, `.sqlite3`, or `.json` file inside the project |
| A deployment fails | Review the snapshot and roll back to the last working version |
| AI repair is unavailable | Check the account tier and daily quota |
