# Folio (归藏)

Pure-Xu cross-platform file explorer with first-class **Tags**, structured **Quick Search**, and a custom search-engine-style **FolioIdx** binary cache store (`index.fidx` + `index.fwal`).

## Features

- **FolioIdx v1 Search Cache Engine** (pure Xu, zero C/SQLite/FFI dependencies):
  - Immutable compact binary segment (`index.fidx`) with CRC32 verification, LEB128 varint encoding, deduplicated directory/extension tables, and **pre-built delta-varint trigram inverted indexes** for zero-rebuild cold startup.
  - Append-only CRC32-framed binary write-ahead log (`index.fwal`) for O(1) incremental updates and crash-safe tail truncation on replay.
- **High-Efficiency Search & Quick Locate (`Cmd+K` / `Cmd+P`)**:
  - UTF-8 3-byte trigram inverted index (accelerates 3+ byte ASCII substrings and 1+ char CJK characters in O(1) lookup).
  - Bentley–Yao galloping intersection for skewed posting lists + `u64` tag bitmask filtering.
  - Structured DSL: `#tag` / `tag:` / `标签:`, `ext:`, `kind:` / `类型:`, `is:dir|file`, `size:`, `mtime:`, `in:`, globs, `re:`, `-exclude`, `|`, `"phrase"`, `content:`.
  - Background incremental directory scanner with `dir_mtimes` skip cache and `#os/fsnotify` watcher.
- **First-Class Tags**: custom colors, sidebar single/multi-tag filtering, row pills, inline inspector manager, rename/move and inode-based tag survival.
- **Shared Assets & Unified System Config**: inherits fonts and unified `system.xun` settings from [`assets`](https://github.com/nouoxu/assets) and launches `assets --settings` directly from the titlebar or `Cmd+,`.
- **Standalone & XuOS Single-Source**: builds cleanly on macOS, Linux, Windows, and XuOS (`xuos-x64` / `xuos-arm64`) with zero `../xuos` coupling.

## Build & Verify

```bash
make check
make verify-standalone
make build && make smoke && make test && make bench
make screenshot
```

See [REFERENCES.md](REFERENCES.md) for algorithms and standards references.
