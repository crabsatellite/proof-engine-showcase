"""Exercise the CLI as a caller would use it."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "odd-sums"


class ShowcaseCLI(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.exhibit = self.root / "exhibit"
        shutil.copytree(EXAMPLE, self.exhibit)
        self.manifest = self.exhibit / "exhibit.json"
        self.reviews = self.root / "reviews.local.json"
        self.output = self.root / "site"

    def command(self, *args, success=True):
        result = subprocess.run(
            [sys.executable, "-m", "proof_engine_showcase.cli", *map(str, args)],
            # Interpreter startup on a slow Windows filesystem can dominate these calls.
            capture_output=True, encoding="utf-8", timeout=90,
        )
        if success:
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)
        self.assertEqual(result.returncode, 1, result.stderr)
        return result.stderr

    def fixture_reviews(self):
        digest = self.command("freeze", self.manifest)["digest"]
        fixtures = [
            dict(role="cold-reader", actor="test-reader", reader_type="simulated", evidence={
                "retelling": "fixture", "application": "fixture", "boundary": "fixture",
            }),
            dict(role="mathematical", actor="test-math", evidence={
                "statement_check": "fixture", "reasoning_check": "fixture", "source_check": "fixture",
            }),
            dict(role="browser", actor="test-browser", evidence={
                "environment": "fixture", "interaction_check": "fixture",
                "keyboard_check": "fixture", "layout_check": "fixture",
            }),
        ]
        return [dict(item, digest=digest, verdict="pass") for item in fixtures]

    def write_reviews(self, reports):
        self.reviews.write_text(json.dumps(reports), encoding="utf-8")

    def write_spec(self, **edits):
        manifest = json.loads(self.manifest.read_text(encoding="utf-8"))
        manifest.update(edits)
        self.manifest.write_text(json.dumps(manifest), encoding="utf-8")

    def test_reviewed_build_copies_only_assets(self):
        (self.exhibit / "private-notes.html").write_text("private", encoding="utf-8")
        self.write_reviews(self.fixture_reviews())
        result = self.command("build", self.manifest, self.output, "--reviews", self.reviews)
        self.assertEqual(result["reader_type"], "simulated")
        self.assertEqual(result["status"], "review-records-checked")
        self.assertEqual([p.name for p in self.output.iterdir()], ["index.html"])
        self.assertEqual((self.output / "index.html").read_bytes(), (self.exhibit / "index.html").read_bytes())
        self.assertIn("already exists", self.command("build", self.manifest, self.output, "--draft", success=False))

    def test_change_to_claim_or_html_invalidates_prior_reviews(self):
        self.write_reviews(self.fixture_reviews())
        spec_bytes = self.manifest.read_bytes()
        self.write_spec(statement="A materially different statement")
        self.assertIn("Stale review", self.command("build", self.manifest, self.output, "--reviews", self.reviews, success=False))
        self.manifest.write_bytes(spec_bytes)
        with (self.exhibit / "index.html").open("ab") as file:
            file.write(b"<!-- revised -->")
        self.assertIn("Stale review", self.command("build", self.manifest, self.output, "--reviews", self.reviews, success=False))
        self.assertFalse(self.output.exists())

    def test_cannot_publish_missing_failed_or_self_review(self):
        reports = self.fixture_reviews()
        self.write_reviews(reports[:-1])
        self.assertIn("browser", self.command("build", self.manifest, self.output, "--reviews", self.reviews, success=False))
        reports[0]["verdict"] = "needs-revision"
        self.write_reviews(reports)
        self.assertIn("Unresolved", self.command("build", self.manifest, self.output, "--reviews", self.reviews, success=False))
        reports[0]["verdict"] = "pass"
        reports[0]["actor"] = "Showcase-maintainer"
        self.write_reviews(reports)
        self.assertIn("separate actor", self.command("build", self.manifest, self.output, "--reviews", self.reviews, success=False))
        self.assertFalse(self.output.exists())

    def test_untrusted_file_names_fail_before_copying(self):
        (self.root / "outside.html").write_text("outside", encoding="utf-8")
        for name in (
            "../outside.html", "C:/outside.html", "sessions/reader.html",
            "reader.private.html", ".env", "secret.json",
        ):
            with self.subTest(name=name):
                self.write_spec(assets=["index.html", name])
                self.command("build", self.manifest, self.output, "--draft", success=False)
                self.assertFalse(self.output.exists())

    def test_first_project_exhibit_requires_its_understanding_project(self):
        self.write_spec(first_project_session="session.json")
        error = self.command("freeze", self.manifest, success=False)
        self.assertIn("Pass --understanding-project", error)
        error = self.command("build", self.manifest, self.output, "--draft", success=False)
        self.assertIn("Pass --understanding-project", error)
        self.assertFalse(self.output.exists())

    def test_source_and_manifest_validation(self):
        self.write_spec(source_url="file:///my-source.pdf")
        self.assertIn("source_url", self.command("freeze", self.manifest, success=False))
        self.write_spec(source_url="#proof", confidential_notes="unrecognized")
        self.assertIn("Unknown manifest fields", self.command("freeze", self.manifest, success=False))

    def test_installed_skill_update_is_explicit(self):
        skills = self.root / "skills"
        target = self.command("install-skill", "--skills-dir", skills)["installed"]
        self.assertTrue(Path(target).is_file())
        self.assertEqual(self.command("install-skill", "--skills-dir", skills)["status"], "current")
        Path(target).write_text("my version", encoding="utf-8")
        self.assertIn("--replace", self.command("install-skill", "--skills-dir", skills, success=False))
        self.assertEqual(Path(target).read_text(encoding="utf-8"), "my version")
        self.assertEqual(self.command("install-skill", "--skills-dir", skills, "--replace")["status"], "installed")


if __name__ == "__main__":
    unittest.main()
