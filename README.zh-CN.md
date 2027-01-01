# Folio（归藏）

纯 Xu 跨平台文件资源管理器，内置**标签系统**、**结构化快速搜索**与类搜索引擎的 **FolioIdx** 二进制缓存引擎（`index.fidx` + `index.fwal`）。

## 核心特性

- **FolioIdx v1 搜索缓存引擎**（纯 Xu，零 C / SQLite / FFI 依赖）：
  - 不可变紧凑二进制段（`index.fidx`）：CRC32 校验、LEB128 变长编码、去重目录/扩展名字典，以及**预构建 delta-varint 三元组倒排索引**，冷启动免重建。
  - 追加式 CRC32 帧二进制 WAL（`index.fwal`）：O(1) 增量写入，异常尾部自动截断恢复。
- **高效搜索与全局快速定位（`Cmd+K` / `Cmd+P`）**：
  - UTF-8 3 字节三元组倒排索引（O(1) 加速 3+ 字节 ASCII 与单字/多字中文检索）。
  - Bentley–Yao 跳跃求交（Galloping Intersection）+ `u64` 标签位掩码单指令过滤。
  - 结构化查询语法：`#tag` / `tag:` / `标签:`、`ext:`、`kind:` / `类型:`、`is:dir|file`、`size:`、`mtime:`、`in:`、通配符、`re:`、`-exclude`、`|`、`"phrase"`、`content:`。
  - 后台增量扫描（`dir_mtimes` 跳过缓存）+ `#os/fsnotify` 目录监听。
- **标签管理**：自定义颜色、侧边栏多标签筛选、行内标签胶囊、重命名/移动与 inode 级标签保留。
- **共享资源包与统一配置**：自动复用 [`assets`](https://github.com/nouoxu/assets) 字体包并继承 `system.xun`；点击标题栏设置按钮或按 `Cmd+,` 可直接唤起 `assets --settings`。

## 构建与验证

```bash
make check
make verify-standalone
make build && make smoke && make test && make bench
make screenshot
```

算法与标准参考见 [REFERENCES.md](REFERENCES.md)。
