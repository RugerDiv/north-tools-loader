# URL Cleaner

URL Cleaner v1.2.17 is a local text-processing tool for URL, domain, ULP, combo, and credential lists. It runs in a terminal or through a local browser interface.

## Purpose

The tool extracts and normalizes URL or domain data while preserving the login and password fields the user wants to keep. It processes local files and does not upload source files to a remote service.

## Supported input

- `.txt`
- `.csv`
- `.log`
- `.lst`
- `.urls`
- Multiple files in one run
- Drag-and-drop upload in the browser interface
- Direct file import in terminal mode

The default input and output folders are created under `Downloads/NorthTools/URLCleaner`. Existing `NorthURLCleaner` folders remain supported. Users can change either folder from the interface or terminal.

## Output formats

| Format | Result |
|---|---|
| Login/password | Keeps user/password or email/password after removing the URL or domain |
| Username/password | Keeps the username and password, without an email domain |
| Email/password | Keeps valid email/password pairs |
| Gmail/password | Keeps Gmail pairs |
| Yahoo/password | Keeps Yahoo pairs |
| Outlook/Hotmail/password | Keeps Outlook or Hotmail pairs |
| Phone/password | Keeps phone-number/password pairs |
| Clean ULP | Normalizes the URL and keeps the login/password fields |
| Clean URLs | Extracts URLs only |
| Domains | Extracts domains only |

## Cleaning controls

- Exact or case-insensitive deduplication
- Skip deduplication for maximum speed and lower memory use
- Drop garbage or invalid lines
- Strip non-ASCII and control characters
- Lowercase login or email values
- Sort output from A to Z
- Merge selected inputs into one file
- Write one output file per input
- Limit the number of output lines
- Set a minimum password length
- Apply include keywords to the raw line or cleaned output
- Apply exclude keywords to the raw line or cleaned output

## URL normalization

The URL modes can independently:

- Strip `http://` or `https://`
- Strip `www.`
- Strip ports
- Strip paths
- Strip query strings and hash fragments
- Strip trailing slashes

## Performance controls

- Worker count from 1 to the available CPU count
- Chunk size from 1 MB to 32 MB
- Write buffer from 4 MB to 64 MB
- Low, normal, or high process priority
- Pause and resume a running job
- Stop a job while preserving partial output
- Live progress, speed, and result statistics

## Workflow

1. Select or create an input folder.
2. Add source files by upload, drag-and-drop, or terminal import.
3. Select one or more input files.
4. Choose an output format.
5. Configure cleaning, filtering, normalization, and performance options.
6. Start the job.
7. Preview or download individual output files, or download the output folder as a ZIP.

## Browser interface

The local browser interface provides:

- Folder browsing and folder creation
- Live input-folder synchronization
- Drag-and-drop uploads
- File selection and deletion
- Advanced controls
- Pause, resume, and stop actions
- Progress and speed reporting
- Output previews
- Individual downloads and ZIP download

## Terminal interface

Terminal mode provides:

- Input and output folder selection
- Input file listing
- File import from a local path
- Output format and deduplication controls
- A direct cleaning run
- Output preview and export

## Privacy

URL Cleaner reads and writes local files. It does not upload source files as part of cleaning. The local session and configuration are stored under `~/.north_tools`.

## Troubleshooting

| Problem | Check |
|---|---|
| No input files appear | Confirm the input folder path and supported file extension |
| Termux cannot see downloads | Run `termux-setup-storage`, allow access, and restart the tool |
| Output is too small | Check garbage filtering, include/exclude keywords, and minimum password length |
| Processing is slow | Increase workers or chunk size only if the device has spare CPU and memory |
| The browser does not open | Open the printed local URL manually |
| A job stops | Review the partial output; the tool preserves completed results when stopped |
