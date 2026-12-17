"""No network or large downloads required."""
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import build


class LibraryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.item = dict(path='Tools/sample', bytes=4, url='https://example.org/file',
                         sha256=hashlib.sha256(b'data').hexdigest())
        (self.root / 'Tools').mkdir()
        self.part = self.root / 'Tools/sample.part'

    def test_partial_resume(self):
        self.part.write_bytes(b'da')

        def complete(cmd, check):
            self.assertIn('--continue-at', cmd)
            with self.part.open('ab') as out:
                out.write(b'ta')

        with patch.object(build.subprocess, 'run', side_effect=complete):
            build.transfer(self.root, self.item)
        self.assertFalse(self.part.exists())
        build.transfer(self.root, self.item, verify=True)

    def test_corruption_stays_partial(self):
        self.part.write_bytes(b'fail')
        with self.assertRaises(ValueError):
            build.transfer(self.root, self.item)
        self.assertTrue(self.part.exists())
        self.assertFalse((self.root / self.item['path']).exists())

    def test_existing_file_is_preserved(self):
        p = self.root / self.item['path']
        p.write_bytes(b'mine')
        with self.assertRaises(ValueError):
            build.transfer(self.root, self.item)
        self.assertEqual(p.read_bytes(), b'mine')

    def test_link_refused(self):
        self.part.symlink_to(self.root / 'outside')
        with self.assertRaises(ValueError):
            build.transfer(self.root, self.item)

    def test_plan_and_cancel_do_not_write(self):
        for args in (['--plan'], []):
            result = subprocess.run([sys.executable, 'build.py', str(self.root), *args],
                                    input='no\n', text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse((self.root / 'Humanity').exists())

    def test_foreign_folder_refused(self):
        (self.root / 'Humanity').mkdir()
        r = subprocess.run([sys.executable, 'build.py', str(self.root), '--plan'],
                           capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('not managed', r.stderr)

    def test_manifest(self):
        items = build.catalog()
        self.assertEqual(set(build.LABELS), {i['pack'] for i in items})
        self.assertLess(sum(i['bytes'] for i in items), 10**12)


if __name__ == '__main__':
    unittest.main()
