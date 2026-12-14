#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-2.1-or-later
"""Inspect a private KonamCAD candidate package without publishing it.

The report is evidence only: it does not determine license compliance, signing,
notarization, runtime correctness, or installer readiness.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import tempfile
from pathlib import Path


LICENSE_NAME = re.compile(r"(^|[/_.-])(license|licence|copying|copyright|notice|third.?party)([/_.-]|$)", re.I)
LEGACY_IDENTITY = re.compile(r"freecad|org\.freecad|freecad\.app", re.I)
TEXT_SUFFIXES = {".txt", ".md", ".html", ".htm", ".desktop", ".plist", ".xml", ".json", ".ini", ".cfg", ".sh", ".py"}
MAX_TEXT_BYTES = 2 * 1024 * 1024
MAX_RECORDED_PATHS = 50000


def run(args: list[str], *, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, cwd=cwd, text=True, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, check=False)


def find_7z() -> str | None:
    for candidate in ("7z", "7za", "7zz"):
        found = shutil.which(candidate)
        if found:
            return found
    if os.name == "nt":
        for base in (os.environ.get("ProgramFiles", r"C:\Program Files"),
                     os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")):
            candidate = Path(base) / "7-Zip" / "7z.exe"
            if candidate.is_file():
                return str(candidate)
    return None


def extract_package(package: Path, root: Path) -> tuple[Path | None, str]:
    suffix = package.suffix.lower()
    if suffix == ".7z":
        tool = find_7z()
        if not tool:
            return None, "7-Zip executable not found; archive content could not be extracted."
        dest = root / "contents"
        dest.mkdir()
        result = run([tool, "x", "-y", f"-o{dest}", str(package)])
        if result.returncode:
            return None, f"7-Zip extraction failed ({result.returncode}): {result.stdout[-3000:]}"
        return dest, "Extracted with 7-Zip."
    if suffix == ".dmg":
        if platform.system() != "Darwin":
            return None, "DMG inspection requires macOS hdiutil."
        mount = root / "mounted"
        mount.mkdir()
        result = run(["hdiutil", "attach", "-readonly", "-nobrowse", "-mountpoint", str(mount), str(package)])
        if result.returncode:
            return None, f"hdiutil attach failed ({result.returncode}): {result.stdout[-3000:]}"
        return mount, "Mounted read-only with hdiutil."
    if suffix == ".appimage":
        dest = root / "squashfs-root"
        dest.mkdir()
        result = run([str(package), "--appimage-extract"], cwd=root)
        if result.returncode:
            return None, f"AppImage self-extraction failed ({result.returncode}): {result.stdout[-3000:]}"
        extracted = root / "squashfs-root"
        if not extracted.is_dir():
            return None, "AppImage extraction completed without a squashfs-root directory."
        return extracted, "Extracted using the AppImage runtime."
    return None, f"Unsupported candidate package extension: {suffix}"


def inspect_tree(tree: Path) -> dict:
    paths: list[str] = []
    license_paths: list[str] = []
    legacy_paths: list[str] = []
    text_hits: list[dict[str, str]] = []
    total_files = 0
    truncated = False
    for item in tree.rglob("*"):
        try:
            rel = item.relative_to(tree).as_posix()
            if item.is_file():
                total_files += 1
                if len(paths) < MAX_RECORDED_PATHS:
                    paths.append(rel)
                else:
                    truncated = True
                if LICENSE_NAME.search(rel):
                    license_paths.append(rel)
                if LEGACY_IDENTITY.search(rel):
                    legacy_paths.append(rel)
                if item.suffix.lower() in TEXT_SUFFIXES:
                    try:
                        if item.stat().st_size <= MAX_TEXT_BYTES:
                            content = item.read_text(encoding="utf-8", errors="ignore")
                            if LEGACY_IDENTITY.search(content):
                                for match in list(LEGACY_IDENTITY.finditer(content))[:5]:
                                    start = max(0, match.start() - 80)
                                    end = min(len(content), match.end() + 120)
                                    text_hits.append({"file": rel, "context": re.sub(r"\s+", " ", content[start:end])})
                    except OSError:
                        pass
        except OSError:
            continue
    return {
        "file_count": total_files,
        "path_listing_truncated": truncated,
        "paths": sorted(paths),
        "license_or_notice_paths": sorted(license_paths),
        "legacy_freecad_path_matches": sorted(legacy_paths),
        "legacy_freecad_text_matches": text_hits[:100],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--source-commit", required=True)
    parser.add_argument("--target-platform", required=True)
    args = parser.parse_args()

    package = args.package.resolve()
    report = {
        "product": "KonamCAD",
        "source_commit": args.source_commit,
        "target_platform": args.target_platform,
        "runner_os": platform.platform(),
        "package": package.name,
        "package_bytes": package.stat().st_size if package.is_file() else None,
        "inspection_status": "INCOMPLETE",
        "extraction_method": None,
        "file_count": 0,
        "license_or_notice_paths": [],
        "legacy_freecad_path_matches": [],
        "legacy_freecad_text_matches": [],
        "paths": [],
        "limitations": [
            "This is a structural package inspection, not a legal compliance determination.",
            "Presence of license filenames does not prove all required notices are complete or correctly attributed.",
            "String matches are leads for manual review; they may include legitimate upstream attribution.",
            "No GUI launch, clean-install, upgrade, uninstall, signing, notarization, or runtime test is performed.",
        ],
    }
    try:
        if not package.is_file():
            raise FileNotFoundError(f"Candidate package not found: {package}")
        with tempfile.TemporaryDirectory(prefix="konamcad-package-audit-") as temp:
            root = Path(temp)
            tree, method = extract_package(package, root)
            report["extraction_method"] = method
            if tree is None:
                report["extraction_error"] = method
            else:
                report.update(inspect_tree(tree))
                report["inspection_status"] = "STRUCTURE_INSPECTED"
            if package.suffix.lower() == ".dmg" and platform.system() == "Darwin":
                run(["hdiutil", "detach", str(tree), "-force"])
    except Exception as exc:  # preserve an evidence report even when tooling is unavailable
        report["extraction_error"] = f"{type(exc).__name__}: {exc}"

    report["license_notice_review"] = (
        "REVIEW_REQUIRED" if report["license_or_notice_paths"] else "NO_LICENSE_NOTICE_FILES_FOUND"
    )
    report["branding_review"] = (
        "LEGACY_IDENTIFIERS_FOUND" if report["legacy_freecad_path_matches"] or report["legacy_freecad_text_matches"]
        else ("NO_MATCHES_IN_SCANNED_PATHS_AND_TEXT" if report["inspection_status"] == "STRUCTURE_INSPECTED" else "NOT_ASSESSED")
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in (
        "inspection_status", "file_count", "license_notice_review", "branding_review", "extraction_error"
    ) if k in report}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
