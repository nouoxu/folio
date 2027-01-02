# Folio (归藏)

Fast, lightweight file manager for organizing, finding, and previewing your files on macOS, Windows, Linux, and XUOS — with color tags, instant search across 100k+ files, effortless drag-and-drop, and built-in media preview.

## Why Use Folio

- **Find any file in milliseconds (`Cmd+K` / `Cmd+P`)**:
  - Instant search across 100,000+ English and Chinese filenames — stays fast even right after launch, and keeps up automatically as files change.
  - Flexible filters when you need them: `#tag` / `tag:` / `标签:`, `ext:`, `kind:` / `类型:`, `is:dir|file`, `size:`, `mtime:`, `in:`, globs, `re:`, `-exclude`, `|`, `"phrase"`, and `content:`.
- **Stay organized with color tags**:
  - Group related files across different folders using simple color tags without moving or duplicating them.
- **Drag and drop anywhere (with undo)**:
  - Drag files and folders between list/grid views, subfolders, sidebar favorites, tags, drives, breadcrumbs, and tabs.
  - Hold `Alt` to copy, drag files straight in from other apps, and press `Cmd/Ctrl+Z` to undo mistakes.
- **Instant preview with `Space` (Quick Look)**:
  - Preview photos (`PNG`, `JPEG`, `GIF`, `WebP`, `BMP`, `SVG`), listen to audio with waveforms (`WAV`, `MP3`, `FLAC`, `OGG`, `M4A`), scrub video keyframes (`MP4`, `MOV`, `WebM`, `MKV`, `AVI`), peek inside archives (`ZIP`, `TAR`, `TAR.GZ`), inspect PDFs, and read highlighted code — without opening extra apps.
- **Light, clean, and consistent**:
  - Low memory usage and quick startup; uncluttered desktop interface with unified About modal (`nouoxu@gmail.com`, WeChat Sponsor QR for CN, [Ko-fi](https://ko-fi.com/ripetap) internationally).
- **Shared fonts & one-place settings**: inherits shared fonts and appearance preferences from [`assets`](https://github.com/nouoxu/assets) (`xu-assets` on Debian/RPM) and opens System Settings directly from the titlebar or `Cmd+,`.
- **Easy cross-platform installers**: macOS (`.dmg`/`.pkg`/`-app.tar.gz`), Windows per-user non-admin (`-setup.exe`/`.zip`), Linux (`.deb`, `.rpm`, single-file zero-root `-setup`, `.tar.gz` across `x64`/`arm64`/`riscv64`/`loongarch64`), and XUOS.

## Build & Verify

```bash
make check
make verify-standalone
make build && make smoke && make test && make bench
make screenshot
```

See [REFERENCES.md](REFERENCES.md) for algorithms and standards references.
