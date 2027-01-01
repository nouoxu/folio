HOST_XU_ROOT ?= $(if $(wildcard ../xu/bin/xu),$(abspath ../xu),$(abspath ../../ripetap/xu))
HOST_XU_BIN := $(HOST_XU_ROOT)/bin/xu
ifeq ($(origin XU), undefined)
ifneq ($(wildcard $(HOST_XU_BIN)),)
XU := $(HOST_XU_BIN)
export XU_ROOT := $(HOST_XU_ROOT)
export XU_STDLIB_ROOT := $(HOST_XU_ROOT)/src
export XUPATH := $(HOST_XU_ROOT)/src
else
XU := xu
endif
endif

ifeq ($(OS),Windows_NT)
FOLIO_BIN := build/folio.exe
else
FOLIO_BIN := build/folio
endif

APP_SRCS := $(shell find . -maxdepth 3 -name '*.xu' ! -path './tests/*' ! -name '*_test.xu') xu.xun
OUT ?= build/screenshot.png

.PHONY: all build folio run smoke screenshot test bench verify-layering verify-version verify-standalone package-host install-app check macos-arm64 macos-x64 linux-x64 linux-arm64 linux-riscv64 linux-loongarch64 windows-x64 windows-arm64 xuos-x64 xuos-arm64 all-targets clean

all: build

build: $(FOLIO_BIN)

folio: $(FOLIO_BIN)

$(FOLIO_BIN): $(APP_SRCS)
	@mkdir -p build
	$(XU) build . -o $(FOLIO_BIN)

run: $(FOLIO_BIN)
	./$(FOLIO_BIN)

smoke: $(FOLIO_BIN)
	./$(FOLIO_BIN) --smoke
	./$(FOLIO_BIN) --version
	./$(FOLIO_BIN) --caps
	@rm -rf /tmp/folio_cli_smoke && mkdir -p /tmp/folio_cli_smoke/sub
	@printf 'fn main() int { << 0 }\n' > /tmp/folio_cli_smoke/hello.xu
	@printf '归藏搜索测试文档\n' > /tmp/folio_cli_smoke/sub/归藏笔记.md
	./$(FOLIO_BIN) --db /tmp/folio_cli_smoke/cache.fidx --index /tmp/folio_cli_smoke
	./$(FOLIO_BIN) --db /tmp/folio_cli_smoke/cache.fidx --tag add important EF4444
	./$(FOLIO_BIN) --db /tmp/folio_cli_smoke/cache.fidx --tag apply /tmp/folio_cli_smoke/hello.xu important
	./$(FOLIO_BIN) --db /tmp/folio_cli_smoke/cache.fidx --search "hello tag:important" --json
	./$(FOLIO_BIN) --db /tmp/folio_cli_smoke/cache.fidx --search "归藏"
	./$(FOLIO_BIN) --db /tmp/folio_cli_smoke/cache.fidx --db-stats
	@rm -rf /tmp/folio_cli_smoke

screenshot: $(FOLIO_BIN)
	./$(FOLIO_BIN) --headless --screenshot $(OUT) .

test:
	$(XU) run tests/store_test.xu
	$(XU) run tests/query_test.xu
	$(XU) run tests/index_test.xu
	$(XU) run tests/app_test.xu
	$(XU) run tests/drag_preview_test.xu

bench:
	@mkdir -p build
	@rm -f build/folio_perf
	$(XU) build tests/perf_test.xu -o build/folio_perf
	./build/folio_perf

verify-layering:
	python3 scripts/check_layering.py

verify-version:
	python3 scripts/check_version.py

verify-standalone:
	@rm -rf /tmp/folio_standalone_verify && mkdir -p /tmp/folio_standalone_verify
	@rsync -a --exclude='.git' --exclude='build' . /tmp/folio_standalone_verify/
	@cd /tmp/folio_standalone_verify && \
	for t in macos-arm64 macos-x64 linux-x64 linux-arm64 linux-riscv64 linux-loongarch64 windows-x64 windows-arm64 xuos-x64 xuos-arm64; do \
		echo "=== standalone $$t ==="; \
		$(XU) check --target=$$t . || { rm -rf /tmp/folio_standalone_verify; exit 1; }; \
	done
	@rm -rf /tmp/folio_standalone_verify
	@echo "PASS: standalone 10-target folio check clean"

check:
	$(XU) check --target=macos-arm64 .
	$(XU) check --target=macos-x64 .
	$(XU) check --target=linux-x64 .
	$(XU) check --target=linux-arm64 .
	$(XU) check --target=linux-riscv64 .
	$(XU) check --target=linux-loongarch64 .
	$(XU) check --target=windows-x64 .
	$(XU) check --target=windows-arm64 .
	$(XU) check --target=xuos-x64 .
	$(XU) check --target=xuos-arm64 .

macos-arm64: build/folio-macos-arm64
build/folio-macos-arm64: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=macos-arm64 . -o $@

macos-x64: build/folio-macos-x64
build/folio-macos-x64: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=macos-x64 . -o $@

linux-x64: build/folio-linux-x64
build/folio-linux-x64: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=linux-x64 . -o $@

linux-arm64: build/folio-linux-arm64
build/folio-linux-arm64: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=linux-arm64 . -o $@

linux-riscv64: build/folio-linux-riscv64
build/folio-linux-riscv64: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=linux-riscv64 . -o $@

linux-loongarch64: build/folio-linux-loongarch64
build/folio-linux-loongarch64: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=linux-loongarch64 . -o $@

windows-x64: build/folio-windows-x64.exe
build/folio-windows-x64.exe: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=windows-x64 --gui . -o $@

windows-arm64: build/folio-windows-arm64.exe
build/folio-windows-arm64.exe: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=windows-arm64 --gui . -o $@

xuos-x64: build/folio.xex
build/folio.xex: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=xuos-x64 . -o $@

xuos-arm64: build/folio-arm64.xex
build/folio-arm64.xex: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=xuos-arm64 . -o $@

all-targets: macos-arm64 macos-x64 linux-x64 linux-arm64 linux-riscv64 linux-loongarch64 windows-x64 windows-arm64 xuos-x64 xuos-arm64

package-host: build
	python3 scripts/package.py --target macos-arm64 --bin $(FOLIO_BIN) --out-dir dist/local-test --archive --macos-app

install-app: build
	python3 scripts/package.py --target macos-arm64 --bin $(FOLIO_BIN) --out-dir dist/local-test --macos-app --install-app /Applications/Folio.app

clean:
	rm -rf build dist
