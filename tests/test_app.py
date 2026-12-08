from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.request
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from catalog import PatternCatalog
from live_debugger import run_java, run_python
from snippets.java_catalog import JAVA_SNIPPETS
from snippets.python_catalog import PYTHON_SNIPPETS
from runManuallyUi import create_server


class MicroservicesPatternsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.catalog = PatternCatalog()

    def test_catalog_groups_and_patterns(self) -> None:
        self.assertEqual(len(self.catalog.groups), 6)
        self.assertEqual(len(self.catalog.patterns), 28)
        self.assertEqual(len(self.catalog.by_id), 28)
        for pattern in self.catalog.patterns:
            self.assertTrue(pattern["intent"])
            self.assertTrue(pattern["roles"])
            self.assertTrue(pattern["useCases"])
            self.assertTrue(pattern["tradeoffs"])

    def test_every_pattern_has_both_languages(self) -> None:
        ids = set(self.catalog.by_id)
        self.assertEqual(set(JAVA_SNIPPETS), ids)
        self.assertEqual(set(PYTHON_SNIPPETS), ids)

    def test_all_python_snippets_execute(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for pattern_id, source in PYTHON_SNIPPETS.items():
                with self.subTest(pattern=pattern_id):
                    path = root / f"{pattern_id}.py"
                    path.write_text(source, encoding="utf-8")
                    completed = subprocess.run(
                        [sys.executable, str(path)],
                        capture_output=True, text=True, timeout=15, check=False,
                    )
                    self.assertEqual(completed.returncode, 0, completed.stderr)

    def test_all_java_snippets_compile_and_execute(self) -> None:
        import shutil
        javac, java = shutil.which("javac"), shutil.which("java")
        if not javac or not java:
            self.skipTest("JDK is unavailable")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for pattern_id, source in JAVA_SNIPPETS.items():
                with self.subTest(pattern=pattern_id):
                    folder = root / pattern_id
                    folder.mkdir()
                    path = folder / "Main.java"
                    path.write_text(source, encoding="utf-8")
                    compiled = subprocess.run(
                        [javac, str(path)],
                        capture_output=True, text=True, timeout=30, check=False,
                    )
                    self.assertEqual(compiled.returncode, 0, compiled.stderr)
                    executed = subprocess.run(
                        [java, "-cp", str(folder), "Main"],
                        capture_output=True, text=True, timeout=15, check=False,
                    )
                    self.assertEqual(executed.returncode, 0, executed.stderr)

    def test_python_live_trace(self) -> None:
        result = run_python(PYTHON_SNIPPETS["idempotent_consumer"])
        self.assertTrue(result["ok"])
        self.assertTrue(result["events"])

    def test_java_live_trace(self) -> None:
        import shutil
        if not shutil.which("jdb") or not shutil.which("javac"):
            self.skipTest("JDB is unavailable")
        result = run_java(JAVA_SNIPPETS["idempotent_consumer"])
        self.assertTrue(result["ok"], result["error"])
        self.assertGreater(len(result["events"]), 1)

    def test_cli_list_and_show(self) -> None:
        listed = subprocess.run(
            [
                sys.executable, str(ROOT / "runManually.py"),
                "--list", "--language", "java",
            ],
            capture_output=True, text=True, timeout=30, check=False,
        )
        self.assertEqual(listed.returncode, 0, listed.stderr)
        self.assertIn("Data and Consistency", listed.stdout)
        shown = subprocess.run(
            [
                sys.executable, str(ROOT / "runManually.py"),
                "--language", "python",
                "--pattern", "transactional_outbox",
                "--show-snippet",
            ],
            capture_output=True, text=True, timeout=30, check=False,
        )
        self.assertEqual(shown.returncode, 0, shown.stderr)
        self.assertIn("Transactional Outbox", shown.stdout)
        self.assertIn("COPYABLE SNIPPET", shown.stdout)

    def test_ui_catalog_api_and_quit(self) -> None:
        server = create_server()
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{server.server_port}"
        try:
            with urllib.request.urlopen(base + "/", timeout=5) as response:
                page = response.read().decode()
            self.assertIn("Search topics", page)
            self.assertIn("Quit server", page)
            self.assertIn("never executed", page)
            self.assertIn("Latest Updates", page)
            with mock.patch("runManuallyUi.check_latest_updates", return_value={
                "academy": "test", "checked_at": "now", "status": "fallback",
                "online": False, "sources": [], "limitation": "test",
            }):
                with urllib.request.urlopen(base + "/api/latest-updates", timeout=5) as response:
                    self.assertEqual(__import__("json").load(response)["status"], "fallback")
            with urllib.request.urlopen(base + "/api/catalog", timeout=5) as response:
                payload = __import__("json").loads(response.read())
            ids = {topic["id"] for group in payload["groups"] for topic in group["topics"]}
            self.assertEqual(ids, set(self.catalog.by_id))
            for topic_id in ids:
                with urllib.request.urlopen(base + "/api/topic/" + topic_id, timeout=5) as response:
                    topic = __import__("json").loads(response.read())
                self.assertEqual(
                    {item["code"] for item in topic["examples"]},
                    {JAVA_SNIPPETS[topic_id], PYTHON_SNIPPETS[topic_id]},
                )
            request = urllib.request.Request(base + "/quit", method="POST")
            with urllib.request.urlopen(request, timeout=5) as response:
                self.assertEqual(response.status, 200)
            thread.join(5)
            self.assertFalse(thread.is_alive())
        finally:
            server.shutdown()
            server.server_close()
            thread.join(5)


if __name__ == "__main__":
    unittest.main()
