# SPDX-License-Identifier: LGPL-2.1-or-later
"""Tests for the KonamCAD Pixi lockfile SBOM inventory."""

import unittest

from src.Tools.konamcad_sbom import build_inventory


class TestKonamCADSBOM(unittest.TestCase):
    def setUp(self):
        self.lock = {
            "packages": [
                {
                    "conda": "https://conda.example/linux-64/alpha-1.2.3-h123.conda",
                    "name": "alpha",
                    "version": "1.2.3",
                    "build": "h123",
                    "sha256": "a" * 64,
                    "license": "MIT",
                    "license_family": "MIT",
                },
                {
                    "pypi": "https://files.example/beta-2.0.whl",
                    "name": "beta",
                    "version": "2.0",
                    "sha256": "b" * 64,
                },
                {
                    "conda": "https://conda.example/win-64/gamma-4.0-h456.conda",
                    "name": "gamma",
                    "version": "4.0",
                    "license": "BSD-3-Clause",
                },
            ],
            "environments": {
                "default": {
                    "packages": {
                        "linux-64": [
                            {"conda": "https://conda.example/linux-64/alpha-1.2.3-h123.conda"},
                            {"pypi": "https://files.example/beta-2.0.whl"},
                        ],
                        "win-64": [
                            {"conda": "https://conda.example/win-64/gamma-4.0-h456.conda"}
                        ],
                    }
                }
            },
        }

    def test_platform_selection_and_component_metadata(self):
        bom, report = build_inventory(self.lock, "linux-64", "deadbeef")
        self.assertEqual(len(bom["components"]), 2)
        self.assertEqual(report["component_count"], 2)
        self.assertEqual(report["components_missing_license_metadata"], 1)
        alpha = next(item for item in bom["components"] if item["name"] == "alpha")
        self.assertEqual(alpha["hashes"][0]["content"], "a" * 64)
        self.assertEqual(alpha["licenses"][0]["license"]["name"], "MIT")
        self.assertIn("deadbeef", str(bom["metadata"]))

    def test_platforms_do_not_mix(self):
        bom, report = build_inventory(self.lock, "win-64")
        self.assertEqual([item["name"] for item in bom["components"]], ["gamma"])
        self.assertEqual(report["components_missing_license_metadata"], 0)


    def test_conda_artifact_metadata_and_distinct_names(self):
        hyphen_url = "https://conda.example/noarch/cached-property-2.0.1-pyhcf101f3_0.conda"
        underscore_url = "https://conda.example/noarch/cached_property-2.0.1-pyhcf101f3_0.conda"
        lock = {
            "packages": [
                {"conda": hyphen_url, "sha256": "a" * 64, "license": "BSD-3-Clause"},
                {"conda": underscore_url, "sha256": "b" * 64, "license": "BSD-3-Clause"},
            ],
            "environments": {
                "default": {
                    "packages": {
                        "linux-64": [{"conda": hyphen_url}, {"conda": underscore_url}]
                    }
                }
            },
        }
        bom, report = build_inventory(lock, "linux-64")
        self.assertEqual(report["component_count"], 2)
        self.assertEqual(
            {(item["name"], item["version"]) for item in bom["components"]},
            {("cached-property", "2.0.1"), ("cached_property", "2.0.1")},
        )
        self.assertEqual(len({item["bom-ref"] for item in bom["components"]}), 2)
        self.assertEqual(len({item["purl"] for item in bom["components"]}), 2)

    def test_unknown_platform_fails_closed(self):
        with self.assertRaises(ValueError):
            build_inventory(self.lock, "linux-arm64")


if __name__ == "__main__":
    unittest.main()
