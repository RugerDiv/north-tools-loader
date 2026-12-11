# Roblox Lookup

Roblox Lookup v1.0.18 is a local batch tool for cleaning usernames, querying public Roblox profile information, applying filters, and exporting structured results.

## Purpose

The tool processes a list of usernames or mixed input, resolves public profiles in batches, optionally enriches each profile, filters results, and writes a selected output format.

## Supported input

- `.txt`
- `.csv`
- `.log`
- `.lst`
- `.jsonl`
- Multiple files
- Username-only lists
- Username plus extra data
- ULP-style input
- Colon, pipe, or semicolon-delimited input

The default folders are created under `Downloads/NorthTools/RobloxLookup`. Existing `NorthRobloxLookup` folders remain supported.

## Input modes

| Mode | Behavior |
|---|---|
| Automatic | Detects username, username plus extra data, ULP, and common delimiters |
| Username only | Accepts usernames only |
| Colon | Uses colon-separated input |
| Pipe | Uses pipe-separated input |
| Semicolon | Uses semicolon-separated input |
| ULP strip | Removes URL or domain prefixes before extracting usernames |

## Pre-check cleaning

Before lookup, the tool can:

- Remove control characters and non-ASCII noise
- Drop garbage tokens
- Validate Roblox username syntax
- Remove duplicate usernames
- Use exact or case-insensitive deduplication
- Preserve, omit, or require extra columns
- Apply include keywords
- Apply exclude keywords
- Save a pre-cleaned copy for review

## Lookup presets

| Preset | Included data |
|---|---|
| Full | Profile, account age, friends, followers, social links, badges, groups, collectibles, and avatar |
| Fast | Core profile and account information |
| Custom | User-selected enrichment fields |

Custom enrichment can independently enable:

- Social links
- Badges
- Groups
- Collectibles
- Avatar data

## Filters

Results can be filtered by:

- Banned status: exclude, include, or banned-only
- Minimum account age
- Maximum account age
- Minimum friends
- Minimum followers
- Minimum collectibles
- Minimum badges
- Minimum groups
- Include keywords
- Exclude keywords
- Maximum result count

## Lookup behavior

- Batch size is configurable
- Requests use a configurable delay
- Failed requests are retried
- Request timeout is configurable
- Worker count adapts to CPU and available memory
- Low-RAM devices and Termux use a smaller worker limit
- HTTP 429 responses use backoff behavior
- Progress is written to a resumable local job state

## Output formats

| Format | Contents |
|---|---|
| TXT report | Structured human-readable profile report |
| CSV | Tabular profile data |
| JSONL | One JSON profile per line |
| Usernames only | Filtered usernames in a plain text list |

Results can be merged into one output or written separately. Sorting supports:

- Input order
- Oldest account first
- Newest account first
- Highest account age
- Most friends
- Most followers
- Most collectibles

## Background jobs

The tool stores job progress under `~/.north_tools/jobs/roblox_lookup_state.json`.

When a browser refreshes or the process is interrupted:

- Completed progress remains saved
- A job can be resumed
- Stopping a job saves partial results
- A resumable checkpoint is retained

## Telegram notifications

Notifications can be sent to:

- The verified North account
- A custom bot with its own token and chat ID
- No destination

Notification triggers can be:

- Job complete
- Progress milestones

## Workflow

1. Select an input folder.
2. Add or select source files.
3. Choose an input mode.
4. Configure pre-cleaning and deduplication.
5. Choose a lookup preset or custom fields.
6. Apply account and social filters.
7. Choose output format and sorting.
8. Configure performance and optional Telegram notifications.
9. Start the lookup.
10. Review, resume, stop, or export results.

## Privacy

The tool reads local files and uses public Roblox API endpoints. It does not publish local input files or private account data. Custom Telegram tokens and chat IDs are stored as local configuration and should not be shared.

## Troubleshooting

| Problem | Check |
|---|---|
| Usernames are skipped | Check strict username validation and pre-clean filters |
| Too few results | Relax account-age, social-count, or keyword filters |
| Requests are slow | Increase delay or reduce workers if the device is throttled |
| HTTP 429 responses occur | Lower worker count and increase delay or retry wait |
| A job does not resume | Confirm the local job state file exists and was not removed |
| Telegram delivery fails | Verify the bot token, chat ID, and network connection |
