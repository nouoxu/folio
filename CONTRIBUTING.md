# Contributing to Folio

Thank you for your interest in contributing to **Folio (归藏)**!

Folio is released under the [MIT License](LICENSE). By submitting a contribution, you agree that your work will be licensed under the same MIT License.

## Branching & Pull Requests

- Target your Pull Requests against the **`dev`** branch (`main` holds verified releases only).
- Keep commits focused and descriptive, and preserve clear attribution.
- Do not include build artifacts (`build/`, `bin/`, `site/dist/`), local cache databases (`*.db*`), logs, or editor temporary files in your PR.

## Architecture & Boundary Invariants

Folio enforces strict modularity and standalone compilation:

1. **Acyclic 9-rank dependency DAG**: `core` → `i18n` → `platform` → `store` → `index` → `render` → `app` → `main` (`tests` at rank 8). Run `python3 scripts/check_layering.py` to verify.
2. **Modular file cap**: Every `.xu` source file must remain strictly under **800 lines**.
3. **Standalone boundary**: Zero `#xuos/*` or `../xuos` references. Folio must check and build cleanly in isolation across all 10 targets.
4. **Version alignment**: Keep `xu.xun`, `manifest.xun`, and `core/primitives.xu` (`FOLIO_VERSION`) in sync.

## Required Local Checks

```bash
python3 scripts/check_layering.py
python3 scripts/check_version.py
make build
make test
make bench
make smoke
make check
make verify-standalone
```

For UI changes, capture and inspect a headless screenshot (`make screenshot`).

## Code Style & Licensing

- Follow existing Xu idioms (zero-GC friendly, explicit error handling, clean helper decomposition).
- When introducing algorithms, protocols, or formal standards from papers or specifications, update [REFERENCES.md](REFERENCES.md) with accurate citations and source module mappings.
