# References & Acknowledgments

Algorithms, data structures, and standards implemented in **Folio (归藏)** (`org.xulang.folio`).

## Search Engine & Indexing

- **Regular Expression Matching with a Trigram Index** — Russ Cox (2012), https://swtch.com/~rsc/regexp/regexp4.html (`index/trigram.xu`, `index/engine_search.xu`).
- **An Almost Optimal Algorithm for Unbounded Searching (Galloping Search)** — Jon Louis Bentley & Andrew Chi-Chih Yao, *Information Processing Letters*, 5(3):82–87, 1976 (`index/trigram.xu`, `gallop_lower_bound`).
- **Inverted Files for Text Search Engines (Delta & Variable-Byte Posting List Compression)** — Justin Zobel & Alistair Moffat, *ACM Computing Surveys*, 38(2), 2006 (`store/seg_codec.xu`, `put_postings`/`get_postings`).
- **The Log-Structured Merge-Tree (LSM-Tree)** — Patrick O'Neil, Edward Cheng, Dieter Gawlick & Elizabeth O'Neil, *Acta Informatica*, 33(4):351–385, 1996 (`store/seg_store.xu`, `store/seg_wal.xu`).
- **Frecency Ranking Heuristic** — Mozilla Places, https://wiki.mozilla.org/User:Jesse/NewFrecency (`index/scorer.xu`, `store/seg_codec.xu`).

## Standards & Specifications

- **UTF-8, a Transformation Format of ISO 10646 (RFC 3629)** — F. Yergeau, https://datatracker.ietf.org/doc/html/rfc3629 (`core/unicode.xu`, `index/trigram.xu`).
- **IEEE 802.3 CRC-32 Checksum** — via Xu stdlib `#hash/crc32` (`store/seg_codec.xu`, `store/seg_wal.xu`).
- **PNG (ISO/IEC 15948 / W3C)**, **RIFF/WAVE & AVI**, **PKWARE ZIP APPNOTE**, **GZIP (RFC 1952)**, **POSIX.1-2024 USTAR**, and **PDF (ISO 32000-2)** — media, archive, and document preview metadata/decoding via Xu stdlib (`app/preview_decode.xu`, `platform/media_audio_host.xu`).
- **XDG Base Directory Specification** — freedesktop.org, https://specifications.freedesktop.org/basedir-spec/latest/ (`platform/paths.xu`).
- **Shared Fonts & System Defaults** — distributed via [`nouoxu/assets`](https://github.com/nouoxu/assets).
