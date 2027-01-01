#!/usr/bin/env python3
"""Package Folio binaries, icons, and platform bundles (reuses shared assets by default)."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import struct
import subprocess
import tarfile
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]

TARGET_BINS = {
    "macos-arm64": ("folio", "build/folio-macos-arm64"),
    "macos-x64": ("folio", "build/folio-macos-x64"),
    "linux-x64": ("folio", "build/folio-linux-x64"),
    "linux-arm64": ("folio", "build/folio-linux-arm64"),
    "linux-riscv64": ("folio", "build/folio-linux-riscv64"),
    "linux-loongarch64": ("folio", "build/folio-linux-loongarch64"),
    "windows-x64": ("folio.exe", "build/folio-windows-x64.exe"),
    "windows-arm64": ("folio.exe", "build/folio-windows-arm64.exe"),
    "xuos-x64": ("folio.xex", "build/folio.xex"),
    "xuos-arm64": ("folio-arm64.xex", "build/folio-arm64.xex"),
}

ICO_SIZES = (16, 24, 32, 48, 64, 128, 256)
ICNS_PNG_TYPES = (
    (16, b"icp4"),
    (32, b"icp5"),
    (64, b"icp6"),
    (128, b"ic07"),
    (256, b"ic08"),
    (512, b"ic09"),
    (1024, b"ic10"),
)

BUNDLE_FONTS = False


def read_version() -> str:
    text = (ROOT / "xu.xun").read_text(encoding="utf-8")
    m = re.search(r"^version:\s*!ver\s+([^\s]+)$", text, re.MULTILINE)
    if not m:
        raise SystemExit("Unable to read version from xu.xun")
    return m.group(1)


def read_xu_version() -> str:
    text = (ROOT / "xu.xun").read_text(encoding="utf-8")
    m = re.search(r"^xu:\s*!ver\s+([^\s]+)$", text, re.MULTILINE)
    return m.group(1) if m else "0.21.12"


def find_xu_compiler() -> str:
    env_xu = os.environ.get("XU")
    if env_xu and Path(env_xu).is_file():
        return env_xu
    for cand in (ROOT.parent.parent / "ripetap/xu/bin", ROOT.parent / "xu/bin"):
        exe = cand / ("xu.exe" if platform.system() == "Windows" else "xu")
        if exe.is_file():
            return str(exe)
    w = shutil.which("xu")
    if w:
        return w
    raise SystemExit("Xu compiler not found; set XU or add xu to PATH")


def xu_build_env() -> dict[str, str]:
    env = os.environ.copy()
    for cand in (ROOT.parent.parent / "ripetap/xu", ROOT.parent / "xu"):
        if cand.is_dir() and "XU_ROOT" not in env:
            env["XU_ROOT"] = str(cand)
            env["XU_STDLIB_ROOT"] = str(cand / "src")
            env["XUPATH"] = str(cand / "src")
            break
    return env


def copy_assets(dest_assets: Path, bundle_fonts: bool | None = None) -> None:
    if dest_assets.exists():
        shutil.rmtree(dest_assets)
    dest_assets.mkdir(parents=True, exist_ok=True)
    logo = ROOT / "assets/logo.png"
    if logo.is_file():
        shutil.copy2(logo, dest_assets / "logo.png")
    use_bundle = BUNDLE_FONTS if bundle_fonts is None else bundle_fonts
    if not use_bundle:
        return
    xu_assets_root = Path(os.environ.get("XU_ASSETS_ROOT", str(ROOT.parent / "assets" if (ROOT.parent / "assets").is_dir() else ROOT.parent / "xu-assets")))
    for item in ("font.ttf", "mono.ttf", "cjk.ttf", "icons.ttf", "FONT_LICENSE.txt"):
        p = xu_assets_root / "fonts" / item
        if p.is_file():
            shutil.copy2(p, dest_assets / item)


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def write_sha256_entry(sums_file: Path, artifact: Path) -> None:
    digest = file_sha256(artifact)
    entries: dict[str, str] = {}
    if sums_file.is_file():
        for line in sums_file.read_text(encoding="utf-8").splitlines():
            parts = line.strip().split(None, 1)
            if len(parts) == 2:
                entries[parts[1].lstrip("*")] = parts[0]
    entries[artifact.name] = digest
    sums_file.write_text("\n".join(f"{entries[k]}  {k}" for k in sorted(entries)) + "\n", encoding="utf-8")


def set_pe_gui_subsystem(exe_path: Path) -> None:
    buf = bytearray(exe_path.read_bytes())
    if len(buf) < 0x40 or buf[:2] != b"MZ":
        raise SystemExit(f"Not a valid PE/MZ executable: {exe_path}")
    pe_off = int.from_bytes(buf[0x3C:0x40], "little")
    opt_off = pe_off + 24
    if pe_off + 24 + 70 > len(buf) or buf[pe_off:pe_off + 4] != b"PE\x00\x00":
        raise SystemExit(f"Invalid PE header in {exe_path}")
    buf[opt_off + 64:opt_off + 68] = b"\x00\x00\x00\x00"
    buf[opt_off + 68:opt_off + 70] = (2).to_bytes(2, "little")
    exe_path.write_bytes(bytes(buf))


def ensure_macos_icon(dest_icns: Path) -> bool:
    svg = ROOT / "site/assets/folio_mark.svg"
    rsvg = shutil.which("rsvg-convert")
    if rsvg and svg.is_file():
        chunks = bytearray()
        with tempfile.TemporaryDirectory(prefix="folio-icns-") as tmp:
            for size, ostype in ICNS_PNG_TYPES:
                p = Path(tmp) / f"icon_{size}.png"
                subprocess.run([rsvg, "-w", str(size), "-h", str(size), str(svg), "-o", str(p)], check=True)
                data = p.read_bytes()
                chunks += ostype + struct.pack(">I", 8 + len(data)) + data
        dest_icns.parent.mkdir(parents=True, exist_ok=True)
        dest_icns.write_bytes(b"icns" + struct.pack(">I", 8 + len(chunks)) + bytes(chunks))
        return True
    fallback = ROOT / "assets/Folio.icns"
    if fallback.is_file():
        dest_icns.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(fallback, dest_icns)
        return True
    return False


def ensure_windows_icon(dest_ico: Path) -> bool:
    svg = ROOT / "site/assets/folio_mark.svg"
    rsvg = shutil.which("rsvg-convert")
    if rsvg and svg.is_file():
        images: list[tuple[int, bytes]] = []
        with tempfile.TemporaryDirectory(prefix="folio-ico-") as tmp:
            for size in ICO_SIZES:
                p = Path(tmp) / f"icon_{size}.png"
                subprocess.run([rsvg, "-w", str(size), "-h", str(size), str(svg), "-o", str(p)], check=True)
                images.append((size, p.read_bytes()))
        header = struct.pack("<HHH", 0, 1, len(images))
        entries = bytearray()
        payload = bytearray()
        offset = 6 + 16 * len(images)
        for size, data in images:
            dim = 0 if size >= 256 else size
            entries += struct.pack("<BBBBHHII", dim, dim, 0, 0, 1, 32, len(data), offset)
            payload += data
            offset += len(data)
        dest_ico.parent.mkdir(parents=True, exist_ok=True)
        dest_ico.write_bytes(header + bytes(entries) + bytes(payload))
        return True
    fallback = ROOT / "assets/Folio.ico"
    if fallback.is_file():
        dest_ico.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(fallback, dest_ico)
        return True
    return False


def build_macos_app(out_dir: Path, target: str, version: str, bin_path: Path, make_archive: bool, keep_app: Path | None) -> Path:
    app_dir = out_dir / "Folio.app"
    if app_dir.exists():
        shutil.rmtree(app_dir)
    contents = app_dir / "Contents"
    macos_dir = contents / "MacOS"
    res_dir = contents / "Resources"
    macos_dir.mkdir(parents=True, exist_ok=True)
    res_dir.mkdir(parents=True, exist_ok=True)
    dst_bin = macos_dir / "folio"
    shutil.copy2(bin_path, dst_bin)
    dst_bin.chmod(0o755)
    copy_assets(res_dir / "assets")
    cfg = ROOT / "config.xun"
    if cfg.is_file():
        shutil.copy2(cfg, res_dir / "config.xun")
    icon_entry = ""
    if ensure_macos_icon(res_dir / "Folio.icns"):
        icon_entry = "    <key>CFBundleIconFile</key>\n    <string>Folio</string>\n"
    plist = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleDevelopmentRegion</key>
    <string>en</string>
    <key>CFBundleDisplayName</key>
    <string>Folio</string>
    <key>CFBundleExecutable</key>
    <string>folio</string>
{icon_entry}    <key>CFBundleIdentifier</key>
    <string>org.xulang.folio</string>
    <key>CFBundleInfoDictionaryVersion</key>
    <string>6.0</string>
    <key>CFBundleName</key>
    <string>Folio</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleShortVersionString</key>
    <string>{version}</string>
    <key>CFBundleVersion</key>
    <string>{version}</string>
    <key>LSMinimumSystemVersion</key>
    <string>12.0</string>
    <key>NSHighResolutionCapable</key>
    <true/>
</dict>
</plist>
"""
    (contents / "Info.plist").write_text(plist, encoding="utf-8")
    if platform.system() == "Darwin" and shutil.which("codesign"):
        subprocess.run(["codesign", "--force", "--sign", "-", "--deep", str(app_dir)], check=True)
    if keep_app is not None:
        if keep_app.exists():
            shutil.rmtree(keep_app)
        keep_app.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(app_dir, keep_app, symlinks=True)
    sums_file = out_dir / "SHA256SUMS.txt"
    if make_archive:
        arch = out_dir / f"folio-{version}-{target}-app.tar.gz"
        with tarfile.open(arch, "w:gz") as tf:
            tf.add(app_dir, arcname=app_dir.name)
        write_sha256_entry(sums_file, arch)
        print(f"PASS: Created {arch.name}")
    if platform.system() == "Darwin" and shutil.which("hdiutil"):
        with tempfile.TemporaryDirectory(prefix="folio-dmg-") as tmp:
            stage = Path(tmp) / "dmg"
            stage.mkdir(parents=True, exist_ok=True)
            shutil.copytree(app_dir, stage / "Folio.app", symlinks=True)
            (stage / "Applications").symlink_to("/Applications")
            dmg = out_dir / f"Folio-{version}-{target}.dmg"
            if dmg.exists():
                dmg.unlink()
            subprocess.run(["hdiutil", "create", "-volname", "Folio", "-srcfolder", str(stage), "-ov", "-format", "UDZO", str(dmg)], check=True, stdout=subprocess.DEVNULL)
            if make_archive:
                write_sha256_entry(sums_file, dmg)
            print(f"PASS: Created {dmg.name}")
    if platform.system() == "Darwin" and shutil.which("pkgbuild"):
        pkg = out_dir / f"Folio-{version}-{target}.pkg"
        if pkg.exists():
            pkg.unlink()
        subprocess.run(["pkgbuild", "--component", str(app_dir), "--install-location", "/Applications", "--identifier", "org.xulang.folio", "--version", version, str(pkg)], check=True, stdout=subprocess.DEVNULL)
        if make_archive:
            write_sha256_entry(sums_file, pkg)
        print(f"PASS: Created {pkg.name}")
    return app_dir


def build_portable_dist(out_dir: Path, target: str, version: str, bin_path: Path, make_archive: bool) -> Path:
    bin_name, _ = TARGET_BINS[target]
    stage = out_dir / f"folio-{version}-{target}"
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir(parents=True, exist_ok=True)
    dst_bin = stage / bin_name
    shutil.copy2(bin_path, dst_bin)
    if target.startswith("windows-"):
        set_pe_gui_subsystem(dst_bin)
    else:
        dst_bin.chmod(0o755)
    copy_assets(stage / "assets")
    for doc in ("config.xun", "LICENSE", "README.md", "README.zh-CN.md", "REFERENCES.md"):
        p = ROOT / doc
        if p.is_file():
            shutil.copy2(p, stage / doc)
    if target.startswith("windows-"):
        ensure_windows_icon(stage / "Folio.ico")
    if target.startswith("xuos-"):
        shutil.copy2(ROOT / "manifest.xun", stage / "manifest.xun")
    if target.startswith("linux-"):
        svg = ROOT / "site/assets/folio_mark.svg"
        if svg.is_file():
            shutil.copy2(svg, stage / "folio.svg")
        desktop = (
            "[Desktop Entry]\nType=Application\nName=Folio\nGenericName=File Explorer\n"
            "Comment=Pure-Xu File Explorer with Tags & FolioIdx Search Engine\n"
            "Exec=folio %F\nIcon=folio\nTerminal=false\nCategories=System;FileManager;Utility;\n"
        )
        (stage / "folio.desktop").write_text(desktop, encoding="utf-8")
        inst = """#!/bin/sh
set -eu
SRC_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
APP_DIR="$HOME/.local/opt/folio"
BIN_DIR="$HOME/.local/bin"
ICON_DIR="$HOME/.local/share/icons/hicolor/scalable/apps"
APPS_DIR="$HOME/.local/share/applications"
mkdir -p "$APP_DIR" "$BIN_DIR" "$ICON_DIR" "$APPS_DIR"
rm -rf "$APP_DIR"/*
cp -R "$SRC_DIR"/* "$APP_DIR/"
ln -sf "$APP_DIR/folio" "$BIN_DIR/folio"
[ -f "$APP_DIR/folio.svg" ] && cp "$APP_DIR/folio.svg" "$ICON_DIR/folio.svg" || true
sed "s|^Exec=.*|Exec=$APP_DIR/folio %F|" "$APP_DIR/folio.desktop" > "$APPS_DIR/folio.desktop"
command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "$APPS_DIR" || true
echo "Installed Folio to $APP_DIR"
"""
        inst_p = stage / "install-desktop.sh"
        inst_p.write_text(inst, encoding="utf-8")
        inst_p.chmod(0o755)
    if make_archive:
        sums_file = out_dir / "SHA256SUMS.txt"
        if target.startswith("windows-"):
            arch = out_dir / f"folio-{version}-{target}.zip"
            with zipfile.ZipFile(arch, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                for p in sorted(stage.rglob("*")):
                    if p.is_file():
                        zf.write(p, p.relative_to(out_dir))
        else:
            arch = out_dir / f"folio-{version}-{target}.tar.gz"
            with tarfile.open(arch, "w:gz") as tf:
                tf.add(stage, arcname=stage.name)
        write_sha256_entry(sums_file, arch)
        print(f"PASS: Created {arch.name}")
    return stage


def build_windows_installer(out_dir: Path, target: str, version: str, stage_dir: Path, make_archive: bool) -> Path:
    xu_bin = find_xu_compiler()
    env = xu_build_env()
    setup_exe = (out_dir / f"Folio-{version}-{target}-setup.exe").resolve()
    with tempfile.TemporaryDirectory(prefix="folio-xupack-") as tmp:
        payload_dir = Path(tmp) / "payload"
        shutil.copytree(stage_dir, payload_dir)
        subprocess.run([
            xu_bin, "setup", "pack", str((ROOT / "setup.xun").resolve()),
            "--version", version, "--target", target, "--format", "exe",
            "--source", str(payload_dir.resolve()),
            "--icon", str((ROOT / "assets/logo.png").resolve()),
            "--license", str((ROOT / "LICENSE").resolve()),
            "--path-dir", "", "--bin", "folio.exe",
            "-o", str(setup_exe),
        ], cwd=ROOT, env=env, check=True)
    res = subprocess.run([xu_bin, "setup", "inspect", str(setup_exe), "--verify", "--json"], cwd=ROOT, env=env, capture_output=True, text=True)
    if res.returncode != 0:
        raise SystemExit(f"xu setup inspect --verify failed:\n{res.stdout}\n{res.stderr}")
    if make_archive:
        write_sha256_entry(out_dir / "SHA256SUMS.txt", setup_exe)
    print(f"PASS: Created Windows installer {setup_exe.name}")
    return setup_exe


def assemble_release(staged_dir: Path, out_dir: Path, tag: str, commit: str, receipt_path: Path | None) -> None:
    version = read_version()
    xu_ver = read_xu_version()
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    discovered: dict[str, Path] = {}
    for p in sorted(staged_dir.rglob("*")):
        if not p.is_file() or p.is_symlink():
            continue
        if p.name.endswith((".tar.gz", ".zip", ".dmg", ".pkg", "-setup.exe")):
            discovered[p.name] = p
    archive_paths: list[Path] = []
    for name in sorted(discovered):
        dst = out_dir / name
        shutil.copy2(discovered[name], dst)
        archive_paths.append(dst)
    sums_lines = [f"{file_sha256(p)}  {p.name}" for p in archive_paths]
    (out_dir / "SHA256SUMS.txt").write_text("\n".join(sums_lines) + "\n", encoding="utf-8")
    notes = [
        f"# Folio {tag}", "",
        f"- **Folio version**: `{version}`",
        f"- **Pinned Xu SDK**: `v{xu_ver}`",
        f"- **Source commit**: `{commit}`",
        f"- **Website**: https://folio.xulang.org",
        f"- **Feedback Email**: `support@ripetap.com`", "",
        "Shared fonts and system defaults are reused from `assets` (install the Xu App Store first or let `setup.exe` download it automatically without admin rights).", "",
        "| File | SHA-256 |", "| --- | --- |",
    ]
    for p in archive_paths:
        notes.append(f"| `{p.name}` | `{file_sha256(p)}` |")
    (out_dir / "RELEASE_NOTES.md").write_text("\n".join(notes) + "\n", encoding="utf-8")
    if receipt_path is not None:
        receipt_path.parent.mkdir(parents=True, exist_ok=True)
        receipt_path.write_text(json.dumps({
            "tag": tag, "version": version, "source_commit": commit,
            "assets": {p.name: {"size": p.stat().st_size, "sha256": file_sha256(p)} for p in archive_paths},
        }, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    global BUNDLE_FONTS
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--target", choices=sorted(TARGET_BINS))
    ap.add_argument("--bin", type=Path)
    ap.add_argument("--out-dir", type=Path, default=ROOT / "dist")
    ap.add_argument("--archive", action="store_true")
    ap.add_argument("--macos-app", action="store_true")
    ap.add_argument("--install-app", type=Path)
    ap.add_argument("--windows-installer", action="store_true")
    ap.add_argument("--bundle-fonts", action="store_true")
    ap.add_argument("--assemble", action="store_true")
    ap.add_argument("--staged-dir", type=Path)
    ap.add_argument("--tag")
    ap.add_argument("--commit", default="local")
    ap.add_argument("--receipt", type=Path)
    args = ap.parse_args()
    BUNDLE_FONTS = args.bundle_fonts
    if args.assemble:
        if not args.staged_dir or not args.tag:
            raise SystemExit("--assemble requires --staged-dir and --tag")
        assemble_release(args.staged_dir, args.out_dir, args.tag, args.commit, args.receipt)
        return 0
    if not args.target or not args.bin:
        raise SystemExit("--target and --bin are required")
    version = read_version()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    stage = build_portable_dist(args.out_dir, args.target, version, args.bin, args.archive)
    if args.macos_app and args.target.startswith("macos-"):
        build_macos_app(args.out_dir, args.target, version, args.bin, args.archive, args.install_app)
    if args.windows_installer and args.target.startswith("windows-"):
        build_windows_installer(args.out_dir, args.target, version, stage, args.archive)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
