# SPDX-License-Identifier: LGPL-2.1-or-later
"""Generate a platform-specific CycloneDX inventory from pixi.lock.

This describes the resolved Pixi environment, not the exact contents of a
built installer/AppImage/macOS bundle. It deliberately reports missing
license metadata instead of treating the inventory as compliance approval.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any
from urllib.parse import quote, urlparse

try:
    import yaml
except ImportError as exc:  # pragma: no cover - exercised by CLI users
    raise SystemExit(
        "PyYAML is required. Run this tool inside the repository Pixi environment."
    ) from exc


UNKNOWN_LICENSES = {"", "unknown", "noassertion", "none", "null", "n/a"}


def _package_key(package: dict[str, Any]) -> tuple[str, str]:
    for package_type in ("conda", "pypi"):
        url = package.get(package_type)
        if isinstance(url, str):
            return package_type, url
    raise ValueError(f"Unsupported Pixi package record: {package!r}")


def _conda_filename_metadata(url: str) -> tuple[str, str, str]:
    filename = Path(urlparse(url).path).name
    stem = re.sub(r"\.(conda|tar\.bz2)$", "", filename, flags=re.IGNORECASE)
    parts = stem.rsplit("-", 2)
    if len(parts) != 3 or not all(parts):
        raise ValueError(f"Cannot parse Conda package filename: {filename}")
    return parts[0], parts[1], parts[2]


def _safe_name(record: dict[str, Any], package_type: str, url: str) -> str:
    name = record.get("name")
    if isinstance(name, str) and name.strip():
        return name.strip()
    if package_type == "conda":
        return _conda_filename_metadata(url)[0]
    filename = Path(urlparse(url).path).name
    stem = re.sub(r"\.whl$", "", filename, flags=re.IGNORECASE)
    return stem or "unknown-package"


def _component(record: dict[str, Any], package_type: str, url: str, platform: str) -> dict[str, Any]:
    conda_version, conda_build = ("", "")
    if package_type == "conda":
        _, conda_version, conda_build = _conda_filename_metadata(url)
    name = _safe_name(record, package_type, url)
    version = str(record.get("version") or conda_version or "unknown")
    build = record.get("build") or conda_build
    normalized_name = name.lower() if package_type == "conda" else re.sub(r"[-_.]+", "-", name).lower()
    purl_type = "pypi" if package_type == "pypi" else "conda"
    qualifiers = []
    if build:
        qualifiers.append("build=" + quote(str(build), safe="._-"))
    qualifiers.append("platform=" + quote(platform, safe="._-"))
    purl = f"pkg:{purl_type}/{normalized_name}@{version}?" + "&".join(qualifiers)
    artifact_hash = record.get("sha256")
    identity_hash = artifact_hash if isinstance(artifact_hash, str) and artifact_hash else hashlib.sha256(url.encode("utf-8")).hexdigest()
    bom_ref = f"urn:konamcad:pixi:{platform}:{identity_hash}"

    hashes = []
    sha256 = record.get("sha256")
    if isinstance(sha256, str) and re.fullmatch(r"[0-9a-fA-F]{64}", sha256):
        hashes.append({"alg": "SHA-256", "content": sha256.lower()})

    component: dict[str, Any] = {
        "type": "library",
        "bom-ref": bom_ref,
        "name": name,
        "version": version,
        "purl": purl,
        "externalReferences": [{"type": "distribution", "url": url}],
        "properties": [
            {"name": "konamcad:inventory-scope", "value": "resolved-pixi-environment"},
            {"name": "konamcad:platform", "value": platform},
            {"name": "konamcad:package-source-type", "value": package_type},
        ],
    }
    if hashes:
        component["hashes"] = hashes
    if isinstance(build, str) and build:
        component["properties"].append({"name": "pixi:build", "value": build})
    license_value = record.get("license")
    license_text = str(license_value).strip() if license_value is not None else ""
    if license_text and license_text.lower() not in UNKNOWN_LICENSES:
        component["licenses"] = [{"license": {"name": license_text}}]
        component["properties"].append({"name": "pixi:license", "value": license_text})
    else:
        component["properties"].append({"name": "konamcad:license-review", "value": "missing-license-metadata"})
    family = record.get("license_family")
    if isinstance(family, str) and family:
        component["properties"].append({"name": "pixi:license-family", "value": family})
    return component


def build_inventory(lock: dict[str, Any], platform: str, source_commit: str | None = None) -> tuple[dict[str, Any], dict[str, Any]]:
    packages = lock.get("packages")
    env_packages = lock.get("environments", {}).get("default", {}).get("packages", {})
    selected = env_packages.get(platform)
    if not isinstance(packages, list) or not isinstance(selected, list):
        raise ValueError(f"Platform {platform!r} is not present in the default Pixi environment")

    records: dict[tuple[str, str], dict[str, Any]] = {}
    for record in packages:
        if isinstance(record, dict):
            records[_package_key(record)] = record

    components = []
    unresolved = []
    seen = set()
    for item in selected:
        if not isinstance(item, dict):
            raise ValueError(f"Invalid package reference for {platform}: {item!r}")
        package_type, url = _package_key(item)
        record = records.get((package_type, url))
        if record is None:
            raise ValueError(f"Lockfile reference has no package metadata: {url}")
        component = _component(record, package_type, url, platform)
        if component["bom-ref"] in seen:
            raise ValueError(f"Duplicate component identity in lockfile: {component['bom-ref']}")
        seen.add(component["bom-ref"])
        components.append(component)
        if "licenses" not in component:
            unresolved.append({
                "name": component["name"],
                "version": component["version"],
                "source_type": package_type,
                "source_url": url,
                "platform": platform,
                "reason": "No license field was present in the Pixi lockfile record.",
            })

    metadata: dict[str, Any] = {
        "timestamp": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "tools": {"components": [{"type": "application", "author": "Konam Automation Platform", "name": "KonamCAD Pixi SBOM generator", "version": "0.1.0"}]},
        "component": {
            "type": "application",
            "name": "KonamCAD",
            "version": "unreleased",
            "properties": [
                {"name": "konamcad:upstream-project", "value": "FreeCAD"},
                {"name": "konamcad:inventory-scope", "value": "resolved-pixi-environment-not-final-binary"},
                {"name": "konamcad:platform", "value": platform},
            ],
        },
    }
    if source_commit:
        metadata["component"]["properties"].append({"name": "konamcad:source-commit", "value": source_commit})

    digest = hashlib.sha256((platform + "|" + "|".join(sorted(seen))).encode("utf-8")).hexdigest()
    bom = {
        "bomFormat": "CycloneDX",
        "specVersion": "1.6",
        "serialNumber": "urn:uuid:" + f"{digest[:8]}-{digest[8:12]}-{digest[12:16]}-{digest[16:20]}-{digest[20:32]}",
        "version": 1,
        "metadata": metadata,
        "components": sorted(components, key=lambda item: (item["name"].lower(), item["version"])),
    }
    report = {
        "platform": platform,
        "inventory_scope": "resolved-pixi-environment-not-final-binary",
        "component_count": len(components),
        "components_missing_license_metadata": len(unresolved),
        "review_required": bool(unresolved),
        "unresolved_components": unresolved,
        "notice_bundle_verified": False,
        "compliance_status": "NOT_ASSESSED",
    }
    return bom, report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lockfile", type=Path, default=Path("pixi.lock"))
    parser.add_argument("--platform", required=True, help="Exact Pixi lockfile platform key, e.g. linux-64 or osx-arm64-macos-14-0")
    parser.add_argument("--output", type=Path, required=True, help="CycloneDX JSON output path")
    parser.add_argument("--review-report", type=Path, required=True, help="JSON report for missing license metadata")
    parser.add_argument("--source-commit", default=None, help="Optional immutable source commit SHA")
    args = parser.parse_args()

    try:
        lock = yaml.safe_load(args.lockfile.read_text(encoding="utf-8"))
        if not isinstance(lock, dict):
            raise ValueError("Pixi lockfile root must be a mapping")
        bom, report = build_inventory(lock, args.platform, args.source_commit)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.review_report.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(bom, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        args.review_report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    except (OSError, ValueError, yaml.YAMLError) as exc:
        print(f"SBOM generation failed: {exc}", file=sys.stderr)
        return 2

    print(
        f"Generated {report['component_count']} components for {args.platform}; "
        f"{report['components_missing_license_metadata']} require license metadata review."
    )
    print("This is a Pixi environment inventory, not a final-artifact SBOM or compliance determination.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
