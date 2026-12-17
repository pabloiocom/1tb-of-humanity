"""Simulate every target on a small drive with no network access."""

import contextlib
import hashlib
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

import build


class Editions(unittest.TestCase):
    def test_inventory(self):
        items = build.catalog()
        self.assertEqual({x["path"] for x in items if not x["sha256"]}, build.LIVE)
        for key, expected in [("pocket", 20), ("essential", 22), ("complete", 367)]:
            group = build.EDITIONS[key]
            self.assertEqual(sum(x["pack"] in group for x in items), expected)
        self.assertEqual(build.EDITIONS["complete"], set(build.LABELS))

    def test_upgrade_and_privacy(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            library = root / "Humanity"
            private = root / "private.txt"
            secret = b"private-sentinel-858845"
            private.write_bytes(secret)
            items = build.catalog()
            bodies = {}
            for item in items:
                path = item["path"]
                data = item["url"].encode()
                if path.endswith(".map"):
                    data = b"mapsforge binary OSM" + bytes(8) + (36).to_bytes(8, "big")
                elif path.endswith(".csv"):
                    data = b"Text#,Type,Issued,Title,Language,Authors"
                elif path.endswith(".tar.zip"):
                    buf = io.BytesIO()
                    with zipfile.ZipFile(buf, "w") as archive:
                        archive.writestr("txt-files.tar", b"books")
                    data = buf.getvalue()
                else:
                    item["sha256"] = hashlib.sha256(data).hexdigest()
                item["bytes"] = len(data)
                bodies[item["url"]] = data
            calls = []

            def run(args, check):
                self.assertEqual(args[:2], ["curl", "-q"])
                self.assertEqual(args[-3], "--output")
                self.assertNotIn(secret.decode(), str(args))
                self.assertTrue(Path(args[-2]).is_relative_to(library))
                calls.append(args[-1])
                Path(args[-2]).write_bytes(bodies[args[-1]])

            def head(args, text=False):
                if args[0] == "sysctl":
                    return b"17179869184"
                self.assertEqual(args[1], "-qfsSIL")
                return f"Content-Length: {len(bodies[args[-1]])}\nLast-Modified: Sun, 08 Nov 2026 22:43:51 GMT\n"

            def invoke(args, answers=()):
                with (
                    patch("sys.argv", ["build.py", str(root), *args]),
                    patch("builtins.input", side_effect=answers),
                    patch.object(
                        build, "catalog", side_effect=lambda: [dict(x) for x in items]
                    ),
                    patch.object(build.subprocess, "run", side_effect=run),
                    patch.object(build.subprocess, "check_output", side_effect=head),
                    patch.object(
                        build.shutil,
                        "disk_usage",
                        return_value=type("Disk", (), {"free": 10**12}),
                    ),
                    contextlib.redirect_stdout(io.StringIO()),
                ):
                    build.main()

            invoke(["--edition", "complete", "--plan"])
            self.assertFalse(library.exists())
            for key, n in [("1", 20), ("2", 22), ("3", 367)]:
                invoke(["--menu"], [key, "YES"])
                self.assertEqual(len(calls), n)
                invoke(["--verify"])
            invoke(["--packs", "all"], ["YES"])
            self.assertCountEqual(calls, [x["url"] for x in items])
            self.assertEqual(private.read_bytes(), secret)
            for path in library.rglob("*"):
                if path.is_file():
                    self.assertNotIn(secret, path.read_bytes())
                    self.assertNotIn(str(root).encode(), path.read_bytes())
            self.assertEqual(
                len(json.loads((library / "library.json").read_text())), 367
            )
            for name in (
                "Offline extras.command",
                "Transcribe audio.command",
                "Read text aloud.command",
                "START HERE.html",
                "Extras/Maps/Viewer/Atlas.java",
            ):
                self.assertTrue((library / name).is_file())
            (library / "Extras/Maps/spain.map").write_bytes(bytes(36))
            with self.assertRaises(ValueError):
                invoke(["--verify"])
