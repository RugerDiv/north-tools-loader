# File Combiner

File Combiner v1.0.16 is a high-speed local tool for combining, filtering, deduplicating, ordering, and splitting text-based files.

## Purpose

The tool reads local files and writes one combined file or several output parts. It is designed for text, CSV, log, list, combo, JSONL, and similar line-based formats.

## Supported input

- `.txt`
- `.csv`
- `.log`
- `.lst`
- `.urls`
- `.combo`
- `.jsonl`
- `.dat`
- Individual files
- Entire folders
- Optional recursive subfolder scanning
- Drag-and-drop upload

The default folders are created under `Downloads/NorthTools/Combiner`.

## Input ordering

Files can be processed in:

- Name A to Z
- Name Z to A
- Newest first
- Oldest first
- Largest first
- Smallest first

## Deduplication

The tool supports:

- No deduplication for maximum streaming speed
- Exact duplicate removal
- Case-insensitive duplicate removal

Deduplication applies to complete lines and preserves the first occurrence.

## Output line order

Lines can be:

- Preserved in input-file order
- Sorted A to Z
- Sorted Z to A
- Randomly shuffled

## Filters

The tool accepts comma-separated include and exclude keywords.

- Include filters keep matching lines.
- Exclude filters drop matching lines.
- Filtering can be applied to the raw line.
- A maximum output-line count can stop processing after a selected limit.

## Formatting

The output can include:

- A custom file prefix
- A line prefix
- A line suffix
- A file-name divider header
- Trimmed leading and trailing whitespace

The default file-name divider is formatted as `# === file.txt ===`.

## Output modes

| Mode | Result |
|---|---|
| Single combined file | Writes one output file |
| Split by lines | Writes parts with a selected number of lines per part |
| Split by size | Writes parts with a selected megabyte limit |

The output folder can be downloaded as a ZIP.

## Performance

The tool uses streaming reads and writes to handle large files without loading the full input into memory. The output write buffer is configurable.

## Browser interface

The browser interface provides:

- Folder selection and browsing
- Drag-and-drop upload
- Live input-folder synchronization
- File selection and deletion
- Recursive folder scanning
- Advanced output controls
- Progress reporting
- Individual output downloads
- ZIP download
- Output-folder cleanup

## Terminal interface

Terminal mode provides:

- Combine all input files
- Combine and remove exact duplicates
- Change input and output folders
- Direct output creation

## Workflow

1. Select or create an input folder.
2. Add files or enable recursive folder scanning.
3. Choose input-file order.
4. Configure deduplication.
5. Configure output line order.
6. Add filters, prefixes, suffixes, headers, and limits.
7. Choose one output file or split output.
8. Start the combine operation.
9. Review and download the output files or ZIP.

## Privacy

File Combiner reads and writes local files. It does not upload source files as part of combining.

## Troubleshooting

| Problem | Check |
|---|---|
| A file is missing | Confirm the extension and recursive-folder setting |
| The output contains duplicates | Enable exact or case-insensitive deduplication |
| The output is not in the expected order | Check input-file order and output-line order |
| The output is too large | Enable line or megabyte splitting |
| A filter removes too much | Review include/exclude keywords and spacing |
| A folder cannot be selected | Confirm the folder exists and is writable |
