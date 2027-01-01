# Folio（归藏）

极简纯 Xu 跨平台文件资源管理器，内置**标签系统**、**结构化快速搜索**、**全场景内外拖拽**、**多格式媒体预览与 `Space` 快速预览**，以及类搜索引擎的 **FolioIdx** 二进制缓存引擎（`index.fidx` + `index.fwal`）。

## 核心特性

- **FolioIdx v1 搜索缓存引擎**（纯 Xu，零 C / SQLite / FFI 依赖）：
  - 不可变紧凑二进制段（`index.fidx`）：CRC32 校验、LEB128 变长编码、去重目录/扩展名字典，以及**预构建 delta-varint 三元组倒排索引**，冷启动免重建。
  - 追加式 CRC32 帧二进制 WAL（`index.fwal`）：O(1) 增量写入，异常尾部自动截断恢复。
- **高效搜索与全局快速定位（`Cmd+K` / `Cmd+P`）**：
  - UTF-8 3 字节三元组倒排索引（O(1) 加速 3+ 字节 ASCII 与单字/多字中文检索）。
  - Bentley–Yao 跳跃求交（Galloping Intersection）+ `u64` 标签位掩码单指令过滤。
  - 结构化查询语法：`#tag` / `tag:` / `标签:`、`ext:`、`kind:` / `类型:`、`is:dir|file`、`size:`、`mtime:`、`in:`、通配符、`re:`、`-exclude`、`|`、`"phrase"`、`content:`。
  - 后台增量扫描（`dir_mtimes` 跳过缓存）+ `#os/fsnotify` 目录监听。
- **全场景内外拖拽**：
  - 支持在列表/网格视图中将文件或目录拖拽至子目录、侧边栏收藏夹、标签、磁盘卷、面包屑与标签页。
  - 支持按住 `Alt` 复制、系统外部文件拖入、高亮投放提示以及 `Cmd/Ctrl+Z` 一键撤销。
- **多格式预览与 `Space` 快速预览**：
  - 支持图片（`PNG`/`JPEG`/`GIF`/`WebP`/`BMP`/`SVG`）、音频波形与播放（`WAV`/`MP3`/`FLAC`/`OGG`/`M4A`）、视频关键帧与时间轴（`MP4`/`MOV`/`WebM`/`MKV`/`AVI`）、压缩包（`ZIP`/`TAR`/`TAR.GZ`）、PDF 元数据与代码预览。
- **极简桌面 UI 与统一关于窗口**：
  - 统一左上角品牌 Logo 与右上角「关于」入口，内置反馈邮箱 `support@ripetap.com`、国内微信赞赏码与海外 [Ko-fi](https://ko-fi.com/ripetap)。
- **共享资源包与统一配置**：自动复用 [`assets`](https://github.com/nouoxu/assets)（Debian/RPM 为 `xu-assets`）字体包并继承 `system.xun`；点击标题栏设置按钮或按 `Cmd+,` 可直接唤起 `assets --settings`。
- **全平台安装包**：macOS（`.dmg`/`.pkg`/`-app.tar.gz`）、Windows 免管理员安装（`-setup.exe`/`.zip`）、Linux（`.deb`、`.rpm`、单文件免 root `-setup` 与 `.tar.gz`，覆盖 `x64`/`arm64`/`riscv64`/`loongarch64`）与 XUOS（`.xex`）。

## 构建与验证

```bash
make check
make verify-standalone
make build && make smoke && make test && make bench
make screenshot
```

算法与标准参考见 [REFERENCES.md](REFERENCES.md)。
