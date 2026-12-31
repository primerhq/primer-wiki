---
title: "Stored files"
summary: "Keep files with a workspace apart from its disk, give the user a link to them, and copy files between the two."
order: 10
tools: [stored_files__list_files, stored_files__read_file, stored_files__write_file, stored_files__copy_from_workspace, stored_files__copy_to_workspace, stored_files__move_file, stored_files__delete_file, stored_files__get_file_link]
related: [workspaces/files-and-log, workspaces/in-session-file-tools, providers/object-store]
---
## What it is
Stored files are files kept with a workspace in the [object store](providers/object-store), apart from the files on its disk. Each has a link that opens in a browser. Use them for results a person should be able to open or keep: a report, an image, an export.

## Concepts
- **Stored or on the disk.** The two never mix. Commands and the [in-session file tools](workspaces/in-session-file-tools) see only the disk; these eight tools see only the stored files. A copy is a separate file: changing one does not change the other.

| | On the disk | Stored |
|---|---|---|
| Good for | work in progress, code, anything a command needs | results to keep or to show |
| When the workspace's machine is stopped or replaced | may be gone | stays |
| A link for the user | no | yes |
| When the workspace is deleted | goes | goes |

- **The workspace.** Every call works on the run's own workspace. Pass `workspace_id` for another one, or when the call comes from outside a session.
- **Access** is the workspace's own. Listing, reading and links need `read`; everything else needs `full`. A workspace you hold no access to answers `not-found`. Every call asks again, so a removed access counts at once.
- **Paths** are relative, such as `reports/may.pdf`, and at most 1024 bytes. Folders need no making: a folder is there while a file is in it. A path cannot be a file and a folder at the same time.
- **Links** look like `/files/<workspace_id>/<path>`, on this primer server. A link opens for anyone who is signed in and may read the workspace; a person who is not signed in is asked to sign in first. Images, audio, video and plain text open in the browser, and PDF files do too when primer is reached over HTTPS or on the same machine. Everything else, HTML included, is downloaded; to show a web page, make an [artifact](human-in-the-loop/artifacts).
- **In the console** people see, upload, move and delete the same files under Platform > Stored Files. A folder has its own address there: `/console/platform/files/<workspace_id>/<folder>`.
- **Size.** A copy passes the bytes on without showing them to you, so size and type do not matter to it. The built-in database store takes files up to 64 MiB; the other stores have no limit here. In a container, a copy to the disk of more than 1 MiB needs `sh`, `cat` and `mv` in the image.

## How to
1. Make the result on the workspace's disk, as any other file.
2. Copy it to the stored files and take the `link` from the answer.
3. Give the user the link as it is, for example as the markdown link `[May report](/files/invoice-parser/reports/may.pdf)`.
4. When a later task needs the file again, find it with a listing and copy it back to the disk.

## Tool calls
### Keep a file from the disk
Copies a file, or a folder with everything in it. For a folder the answer is `{copied, failed}`, and one file that fails does not stop the others.

```json
{"tool": "stored_files__copy_from_workspace", "arguments": {"src": "out/may.pdf", "dst": "reports/may.pdf"}}
```

Reference: [`stored_files__copy_from_workspace`](reference/tools/stored_files/copy_from_workspace)

### Keep a text you write
Writes a text without a file on the disk. The media type comes from the name unless you pass `mime_type`.

```json
{"tool": "stored_files__write_file", "arguments": {"path": "notes/plan.md", "content": "# Plan\n\nParse the March invoices.\n"}}
```

Reference: [`stored_files__write_file`](reference/tools/stored_files/write_file)

### List
Answers the folders and files directly in a folder, or every file below it with `recursive: true`. A page holds up to 100 files. Pass `next_cursor` as `cursor` for the next one.

```json
{"tool": "stored_files__list_files", "arguments": {"under": "reports"}}
```

Reference: [`stored_files__list_files`](reference/tools/stored_files/list_files)

### Get a link
Writing, copying and listing answer the link too, so you need this only when you have nothing but the path.

```json
{"tool": "stored_files__get_file_link", "arguments": {"path": "reports/may.pdf"}}
```

Reference: [`stored_files__get_file_link`](reference/tools/stored_files/get_file_link)

### Read a text
Answers lines from `offset`, about 40 KB at a time. Pass `next_offset` as `offset` to go on; it is null at the end. A single line longer than that is cut, and `line_cut` is then true.

```json
{"tool": "stored_files__read_file", "arguments": {"path": "notes/plan.md"}}
```

Reference: [`stored_files__read_file`](reference/tools/stored_files/read_file)

### Bring a file to the disk
Copies a stored file or folder to the workspace's disk, for a command or because it is not text. It replaces what is there.

```json
{"tool": "stored_files__copy_to_workspace", "arguments": {"src": "data/sales.xlsx", "dst": "in/sales.xlsx"}}
```

Reference: [`stored_files__copy_to_workspace`](reference/tools/stored_files/copy_to_workspace)

### Move or rename
Moves a file or a whole folder, at once or not at all, and answers how many files moved.

```json
{"tool": "stored_files__move_file", "arguments": {"src": "reports/may.pdf", "dst": "archive/2026/may.pdf"}}
```

Reference: [`stored_files__move_file`](reference/tools/stored_files/move_file)

### Delete
Deletes a file, or a folder with `recursive: true`.

```json
{"tool": "stored_files__delete_file", "arguments": {"path": "drafts", "recursive": true}}
```

Reference: [`stored_files__delete_file`](reference/tools/stored_files/delete_file)

## Gotchas
- Writing and copying replace the file at that path. Pass `overwrite: false` to get a `conflict` instead.
- A move never replaces anything: a taken `dst` is a `conflict`.
- After a move the old link stops working, so give the user the new one.
- Reading a file that is not text is a `bad-request` that names its type and size. Copy it to the disk and use a command.
- A folder copy leaves out symbolic links and primer's own `.state/` and `.tmp/` folders.
- A deleted file cannot be brought back.
- A Stop ends a copy. Each file arrives whole or not at all, and the files copied before it stay.

## Related
[Files and the log](workspaces/files-and-log), [in-session file tools](workspaces/in-session-file-tools), [object store](providers/object-store).
