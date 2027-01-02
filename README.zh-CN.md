# Folio（归藏）

轻快顺手的跨平台文件管理器，专为日常浏览、分类整理、秒找文件和快速预览设计 —— 内置多色标签、十万级文件瞬时搜索、全场景拖拽与空格键预览，支持 macOS、Windows、Linux 与 XUOS。

## 主要用途与优点

- **十万级文件秒搜定位（`Cmd+K` / `Cmd+P`）**：
  - 刚打开就能立刻搜，中英文文件名都能瞬间出结果，文件夹变动后自动同步更新。
  - 支持按需组合筛选：`#tag` / `tag:` / `标签:`、`ext:`、`kind:` / `类型:`、`is:dir|file`、`size:`、`mtime:`、`in:`、通配符、`re:`、`-exclude`、`|`、`"phrase"`、`content:`。
- **用彩色标签轻松整理**：
  - 不用反复移动或复制文件，就能把分散在不同目录里的相关资料归为一类。
- **顺手的拖拽与一键撤销**：
  - 支持在列表/网格视图中将文件或文件夹直接拖到子目录、侧边栏收藏夹、标签、磁盘卷、面包屑和标签页。
  - 按住 `Alt` 即可复制，支持从系统其他窗口直接拖入，误操作可随时 `Cmd/Ctrl+Z` 撤销。
- **按 `Space` 立刻预览，少装多余软件**：
  - 直接预览图片（`PNG`/`JPEG`/`GIF`/`WebP`/`BMP`/`SVG`）、播放音频并查看波形（`WAV`/`MP3`/`FLAC`/`OGG`/`M4A`）、查看视频关键帧与时间轴（`MP4`/`MOV`/`WebM`/`MKV`/`AVI`）、浏览压缩包（`ZIP`/`TAR`/`TAR.GZ`）、查看 PDF 与高亮代码。
- **轻量简洁、省心统一**：
  - 启动快、内存占用低，界面清爽不打扰；统一左上角品牌 Logo 与右上角「关于」入口，内置反馈邮箱 `nouoxu@gmail.com`、国内微信赞赏码与海外 [Ko-fi](https://ko-fi.com/ripetap)。
- **共享字体与统一设置**：自动复用 [`assets`](https://github.com/nouoxu/assets)（Debian/RPM 为 `xu-assets`）共享字体并同步外观设置；点击标题栏设置按钮或按 `Cmd+,` 即可打开系统设置。
- **全平台开箱即装**：macOS（`.dmg`/`.pkg`/`-app.tar.gz`）、Windows 免管理员安装（`-setup.exe`/`.zip`）、Linux（`.deb`、`.rpm`、单文件免 root `-setup` 与 `.tar.gz`，覆盖 `x64`/`arm64`/`riscv64`/`loongarch64`）与 XUOS。

## 构建与验证

```bash
make check
make verify-standalone
make build && make smoke && make test && make bench
make screenshot
```

算法与标准参考见 [REFERENCES.md](REFERENCES.md)。
