"""Synthetic ZIP controls only; the historical Backpacks package is not distributed."""
import io
import stat
import sys
import unittest
import warnings
import zipfile
import zlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from verify_recovered_source import verify, digest, HISTORICAL_SOURCE_BYTES, HISTORICAL_SOURCE_SHA256


def fixture(rows):
    stream = io.BytesIO()
    with warnings.catch_warnings(), zipfile.ZipFile(stream, 'w', zipfile.ZIP_DEFLATED) as archive:
        warnings.simplefilter('ignore', UserWarning)
        for name, body in rows:
            archive.writestr(name, body)
    return stream.getvalue()


def audit(raw):
    return verify(io.BytesIO(raw), len(raw), digest(raw))


class RecoveryArchiveTests(unittest.TestCase):
    def test_exact_readback_is_not_build_or_gameplay_proof(self):
        raw = fixture([('build.gradle', b'// fixture'), ('src/main/java/Example.java', b'class Example {}'),
                       ('src/main/resources/empty.json', b'{}'), ('LICENSE.txt', b'fixture notice'), ('empty/', b'')])
        evidence = audit(raw)
        self.assertTrue(evidence['archiveIdentityVerified'])
        self.assertTrue(evidence['memberIntegrityVerified'])
        self.assertEqual(evidence['memberCount'], 5)
        self.assertEqual((evidence['javaFiles'], evidence['gradleFiles'], evidence['resourceFiles']), (1, 1, 1))
        self.assertEqual(evidence['noticeCandidates'], ['LICENSE.txt'])
        self.assertEqual(evidence['members'][1]['sha256'], digest(b'class Example {}'))
        for field in ('reproducedBuild', 'nativeGameplayVerified', 'readyForPublication'):
            self.assertFalse(evidence[field])

    def test_exact_historical_seal_cannot_be_replaced_by_synthetic_zip(self):
        raw = fixture([('source.java', b'fixture')])
        with self.assertRaisesRegex(ValueError, 'length or SHA-256'):
            verify(io.BytesIO(raw), HISTORICAL_SOURCE_BYTES, HISTORICAL_SOURCE_SHA256)
        with self.assertRaisesRegex(ValueError, 'length or SHA-256'):
            verify(io.BytesIO(raw), len(raw), '0' * 64)
        with self.assertRaisesRegex(ValueError, 'length or SHA-256'):
            verify(io.BytesIO(raw + b'junk'), len(raw), digest(raw))

    def test_unsafe_and_colliding_paths_fail_without_extraction(self):
        for rows in [[('../outside.txt', b'a')], [('/rooted', b'a')], [('C:/rooted', b'a')],
                     [('dir\\file', b'a')], [('dir/file.', b'a')], [('same', b'a'), ('SAME', b'b')],
                     [('same', b'a'), ('same', b'b')], [('file', b'a'), ('file/child', b'b')], []]:
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                audit(fixture(rows))
        link = zipfile.ZipInfo('linked')
        link.create_system = 3
        link.external_attr = (stat.S_IFLNK | 0o777) << 16
        with self.assertRaisesRegex(ValueError, 'Linked or nonregular'):
            audit(fixture([(link, b'elsewhere')]))

    def test_corrupt_member_fails_even_with_resealed_archive(self):
        raw = bytearray(fixture([('fixture.txt', b'12345' * 100)]))
        offset = raw.find(b'PK\x03\x04')
        name_size = int.from_bytes(raw[offset+26:offset+28], 'little')
        extra_size = int.from_bytes(raw[offset+28:offset+30], 'little')
        payload = offset + 30 + name_size + extra_size
        raw[payload] ^= 0xff
        with self.assertRaises((zipfile.BadZipFile, zlib.error)):
            audit(bytes(raw))


if __name__ == '__main__':
    unittest.main()
