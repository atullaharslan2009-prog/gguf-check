import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "gguf_check.py"


class CommandTests(unittest.TestCase):
    def run_check(self, data, *flags):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder) / "model with spaces.gguf"
            if data is not None:
                p.write_bytes(data)
            return subprocess.run(
                [sys.executable, str(SCRIPT), str(p), *flags],
                capture_output=True, text=True, check=False,
            )

    def test_multichunk_file_matches(self):
        data = b"GGUF" + (3).to_bytes(4, "little") + bytes(2_300_031)
        expected = hashlib.sha256(data).hexdigest()
        r = self.run_check(data, "--sha256", expected.upper())
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(expected, r.stdout)
        self.assertIn(f"{len(data)} bytes", r.stdout)
        self.assertIn("Integrity: VERIFIED against the supplied SHA-256.", r.stdout)

    def test_v2(self):
        r = self.run_check(b"GGUF" + (2).to_bytes(4, "little") + bytes(16))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("version: 2", r.stdout)
        self.assertIn("Integrity: NOT VERIFIED", r.stdout)

    def test_header_only_does_not_verify_integrity(self):
        data = b"GGUF" + (3).to_bytes(4, "little") + (1).to_bytes(8, "little") + bytes(8)
        r = self.run_check(data)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Header: recognized (fixed header only).", r.stdout)
        self.assertIn("Integrity: NOT VERIFIED", r.stdout)
        self.assertNotIn("Integrity: VERIFIED", r.stdout)

    def test_payload_exactly_one_read_chunk(self):
        data = b"GGUF" + (3).to_bytes(4, "little") + bytes(16 + 1024 * 1024)
        digest = hashlib.sha256(data).hexdigest()
        r = self.run_check(data, "--sha256", digest)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f"SHA-256: {digest}", r.stdout)
        self.assertIn("Integrity: VERIFIED", r.stdout)

    def test_v3_big_endian(self):
        r = self.run_check(b"GGUF" + (3).to_bytes(4, "big") + bytes(16))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("version: 3", r.stdout)

    def test_truncated(self):
        self.assertIn("incomplete", self.run_check(b"GGUF\x03").stderr)

    def test_html_download_is_rejected(self):
        r = self.run_check(b"<html>download failed</html>")
        self.assertEqual(r.returncode, 1)
        self.assertIn("Not a GGUF file", r.stderr)

    def test_unknown_version(self):
        self.assertIn("Unsupported", self.run_check(b"GGUF" + bytes(20)).stderr)

    def test_missing_file(self):
        self.assertEqual(self.run_check(None).returncode, 1)

    def test_digest_mismatch(self):
        r = self.run_check(b"GGUF" + (3).to_bytes(4, "little") + bytes(16),
                           "--sha256", "0" * 64)
        self.assertEqual(r.returncode, 1)
        self.assertIn("mismatch", r.stderr)
        self.assertNotIn("Integrity: VERIFIED", r.stdout)

    def test_invalid_argument(self):
        self.assertEqual(self.run_check(b"", "--sha256", "abc").returncode, 2)
