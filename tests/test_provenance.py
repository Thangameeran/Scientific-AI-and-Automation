import hashlib
import tempfile
import unittest
from pathlib import Path
from src.provenance import build_manifest, verify, evidence_index


class ProvenanceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / 'a.txt').write_bytes(b'abc')
        self.entry = {'path': 'a.txt', 'role': 'input', 'description': 'fictional'}

    def test_hash(self):
        self.assertEqual(build_manifest(self.root, [self.entry])['files'][0]['sha256'], hashlib.sha256(b'abc').hexdigest())

    def test_verify(self):
        self.assertTrue(verify(self.root, build_manifest(self.root, [self.entry]))['verified'])

    def test_tampering(self):
        m = build_manifest(self.root, [self.entry])
        (self.root / 'a.txt').write_bytes(b'abd')
        self.assertFalse(verify(self.root, m)['verified'])

    def test_missing(self):
        m = build_manifest(self.root, [self.entry])
        (self.root / 'a.txt').unlink()
        self.assertFalse(verify(self.root, m)['verified'])

    def test_traversal(self):
        with self.assertRaises(ValueError):
            build_manifest(self.root, [{**self.entry, 'path': '../a.txt'}])

    def test_absolute(self):
        with self.assertRaises(ValueError):
            build_manifest(self.root, [{**self.entry, 'path': str(self.root / 'a.txt')}])

    def test_symlink(self):
        (self.root / 'link').symlink_to(self.root / 'a.txt')
        with self.assertRaises(ValueError):
            build_manifest(self.root, [{**self.entry, 'path': 'link'}])

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            build_manifest(self.root, [self.entry, self.entry])

    def test_role(self):
        with self.assertRaises(ValueError):
            build_manifest(self.root, [{**self.entry, 'role': 'unknown'}])

    def test_order(self):
        (self.root / 'b.txt').write_bytes(b'xyz')
        other = {**self.entry, 'path': 'b.txt'}
        self.assertEqual(build_manifest(self.root, [other, self.entry]), build_manifest(self.root, [self.entry, other]))

    def test_index(self):
        e = evidence_index(build_manifest(self.root, [self.entry]))['records'][0]
        self.assertEqual(e['evidence_id'], 'E001')
        self.assertNotIn('content', e)

    def test_empty(self):
        with self.assertRaises(ValueError):
            build_manifest(self.root, [])
