# Folio (归藏)

Minimalist pure-Xu cross-platform file explorer with first-class **Tags**, structured **Quick Search**, full **Drag-and-Drop**, rich **Media Preview & Quick Look**, and a custom search-engine-style **FolioIdx** binary cache store (`index.fidx` + `index.fwal`).

## Features

- **FolioIdx v1 Search Cache Engine** (pure Xu, zero C/SQLite/FFI dependencies):
  - Immutable compact binary segment (`index.fidx`) with CRC32 verification, LEB128 varint encoding, deduplicated directory/extension tables, and **pre-built delta-varint trigram inverted indexes** for zero-rebuild cold startup.
  - Append-only CRC32-framed binary write-ahead log (`index.fwal`) for O(1) incremental updates and crash-safe tail truncation on replay.
- **High-Efficiency Search & Quick Locate (`Cmd+K` / `Cmd+P`)**:
  - UTF-8 3-byte trigram inverted index (accelerates 3+ byte ASCII substrings and 1+ char CJK characters in O(1) lookup).
  - Bentley–Yao galloping intersection for skewed posting lists + `u64` tag bitmask filtering.
  - Structured DSL: `#tag` / `tag:` / `标签:`, `ext:`, `kind:` / `类型:`, `is:dir|file`, `size:`, `mtime:`, `in:`, globs, `re:`, `-exclude`, `|`, `"phrase"`, `content:`.
  - Background incremental directory scanner with `dir_mtimes` skip cache and `#os/fsnotify` watcher.
- **Full Internal & External Drag-and-Drop**:
  - Drag files and folders across list/grid views onto subfolders, sidebar favorites, tags, volumes, breadcrumbs, or tabs.
  - Supports `Alt` copy modifier, external OS file drop-in, hover highlights, and `Cmd/Ctrl+Z` undo.
- **Rich Media Preview & `Space` Quick Look**:
  - Images (`PNG`, `JPEG`, `GIF`, `WebP`, `BMP`, `SVG`), audio waveforms & playback (`WAV`, `MP3`, `FLAC`, `OGG`, `M4A`), video keyframes & timeline (`MP4`, `MOV`, `WebM`, `MKV`, `AVI`), archives (`ZIP`, `TAR`, `TAR.GZ`), PDF metadata, and syntax-highlighted code.
- **Minimalist Desktop UI & Unified About**:
  - Clean layout with top-left brand Logo and top-right About modal (`support@ripetap.com`, WeChat Sponsor QR for CN, [Ko-fi](https://ko-fi.com/ripetap) internationally).
- **Shared Assets & Unified System Config**: inherits fonts and `system.xun` settings from [`assets`](https://github.com/nouoxu/assets) (`xu-assets` on Debian/RPM) and launches `assets --settings` directly from the titlebar or `Cmd+,`.
- **Cross-Platform Installers**: macOS (`.dmg`/`.pkg`/`-app.tar.gz`), Windows per-user non-admin (`-setup.exe`/`.zip`), Linux (`.deb`, `.rpm`, single-file zero-root `-setup`, `.tar.gz` across `x64`/`arm64`/`riscv64`/`loongarch64`), and XUOS (`.xex`).

## Build & Verify

```bash
make check
make verify-standalone
make build && make smoke && make test && make bench
make screenshot
```

See [REFERENCES.md](REFERENCES.md) for algorithms and standards references.
