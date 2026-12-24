"""Zero-dependency unit tests for web-audit-skills helper scripts."""
from __future__ import annotations

import importlib.util
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


def load_module(name: str, rel_path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


extract_jsonld = load_module(
    "extract_jsonld", "skills/structured-data/scripts/extract_jsonld.py"
)
check_headers = load_module(
    "check_headers", "skills/security-headers/scripts/check_headers.py"
)


class TestExtractJsonLD(unittest.TestCase):
    def test_flatten_graph(self):
        payload = {"@context": "https://schema.org", "@graph": [{"@type": "Organization"}, {"@type": "WebSite"}]}
        nodes = extract_jsonld.flatten(payload)
        self.assertEqual(len(nodes), 2)
        self.assertEqual(nodes[0]["@type"], "Organization")

    def test_check_node_valid_and_missing(self):
        valid_org = {"@type": "Organization", "name": "MGH.CO", "url": "https://mghdotco.ir", "logo": "https://mghdotco.ir/logo.png"}
        self.assertEqual(extract_jsonld.check_node(valid_org), [])

        bad_org = {"@type": "Organization", "name": "MGH.CO", "url": "/relative"}
        problems = extract_jsonld.check_node(bad_org)
        self.assertTrue(any("logo" in p for p in problems))
        self.assertTrue(any("relative" in p for p in problems))


class TestCheckHeadersHelpers(unittest.TestCase):
    def test_hsts_rules(self):
        self.assertTrue(check_headers._hsts_ok("max-age=31536000; includesubdomains"))
        self.assertFalse(check_headers._hsts_ok("max-age=3600"))
        self.assertTrue(check_headers._hsts_warn("max-age=86400"))

    def test_csp_rules(self):
        strong = "default-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'"
        self.assertTrue(check_headers._csp_ok(strong))
        self.assertFalse(check_headers._csp_ok("default-src 'self'"))
        self.assertTrue(check_headers._csp_warn("default-src 'self'"))

    def test_xfo_rules(self):
        self.assertTrue(check_headers._xfo_ok("DENY"))
        self.assertTrue(check_headers._xfo_ok("sameorigin"))
        self.assertFalse(check_headers._xfo_ok("ALLOWALL"))


class TestValidateCLI(unittest.TestCase):
    def test_validate_py_succeeds(self):
        res = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "validate.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, msg=res.stderr + res.stdout)
        self.assertIn("All 7 skills valid", res.stdout)


if __name__ == "__main__":
    unittest.main()
