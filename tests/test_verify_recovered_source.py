"""Synthetic ZIP controls only; the historical Backpacks package is not distributed."""
import io
import os
import tempfile
import stat
import subprocess
import sys
import unittest
import warnings
import zipfile
import zlib
from unittest.mock import patch
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from verify_recovered_source import open_regular_archive, verify, digest, HISTORICAL_SOURCE_BYTES, HISTORICAL_SOURCE_SHA256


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
    def test_archive_path_must_be_regular_and_descriptor_is_verified(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / 'source.zip'
            raw = fixture([('source.java', b'fixture')])
            path.write_bytes(raw)
            with open_regular_archive(path) as stream:
                self.assertEqual(verify(stream, len(raw), digest(raw))['memberCount'], 1)
            with self.assertRaisesRegex(ValueError, 'regular file'):
                open_regular_archive(Path(root))
            link = Path(root) / 'linked.zip'
            try:
                link.symlink_to(path)
            except (OSError, NotImplementedError):
                pass  # Windows runner may lack symlink creation privileges.
            else:
                with self.assertRaisesRegex(ValueError, 'regular file'):
                    open_regular_archive(link)
            read_fd, write_fd = os.pipe()
            try:
                # Simulate a check/open replacement with a real pipe descriptor.
                raced_fd = os.dup(read_fd)
                with patch('verify_recovered_source.os.open', return_value=raced_fd) as opened:
                    with self.assertRaisesRegex(ValueError, 'descriptor is not a regular file'):
                        open_regular_archive(path)
                    flags = opened.call_args.args[1]
                    for flag in ('O_NONBLOCK', 'O_NOFOLLOW'):
                        if hasattr(os, flag):
                            self.assertTrue(flags & getattr(os, flag))
                with self.assertRaises(OSError):
                    os.fstat(raced_fd)
            finally:
                os.close(read_fd)
                os.close(write_fd)

    @unittest.skipUnless(hasattr(os, 'mkfifo'), 'POSIX named pipe support required')
    def test_named_fifo_is_rejected_before_open_and_symlink_is_not_followed(self):
        with tempfile.TemporaryDirectory() as root:
            fifo = Path(root) / 'source.zip'
            os.mkfifo(fifo)
            link = Path(root) / 'link.zip'
            link.symlink_to(fifo)
            for path in (fifo, link):
                with self.subTest(path=path), patch('verify_recovered_source.os.open') as opened:
                    with self.assertRaisesRegex(ValueError, 'regular file'):
                        open_regular_archive(path)
                    opened.assert_not_called()
                result = subprocess.run([sys.executable, str(Path(__file__).resolve().parents[1] / 'tools' / 'verify_recovered_source.py'), str(path)], capture_output=True, text=True, timeout=3)
                self.assertEqual(result.returncode, 1)
                self.assertIn('regular file', result.stderr)
                self.assertEqual(result.stdout, '')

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
                     [('dir/file.', b'a')], [('same', b'a'), ('SAME', b'b')],
                     [('same', b'a'), ('same', b'b')], [('file', b'a'), ('file/child', b'b')], []]:
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                audit(fixture(rows))
        # zipfile normalizes host separators when writing (notably on Windows).
        # Put the literal backslash in both wire-format name fields so this case
        # actually tests unsafe archive bytes on every host.
        backslash = fixture([('dir/file', b'a')])
        self.assertEqual(backslash.count(b'dir/file'), 2)
        backslash = backslash.replace(b'dir/file', b'dir\\file')
        with zipfile.ZipFile(io.BytesIO(backslash)) as archive:
            self.assertEqual(archive.infolist()[0].orig_filename, 'dir\\file')
        with self.assertRaisesRegex(ValueError, 'Unusable archive member path'):
            audit(backslash)
        link = zipfile.ZipInfo('linked')
        link.create_system = 3
        link.external_attr = (stat.S_IFLNK | 0o777) << 16
        with self.assertRaisesRegex(ValueError, 'Linked or nonregular'):
            audit(fixture([(link, b'elsewhere')]))

    def test_implicit_parent_case_and_portable_components_are_unambiguous(self):
        for rows in [
            [('SRC/one.java', b'a'), ('src/two.java', b'b')],
            [('src/Tree/one.java', b'a'), ('src/tree/two.java', b'b')],
            [('src/one.java', b'a'), ('SRC/', b'')],
            [('SRC/', b''), ('src/one.java', b'a')],
            [('src/child.java', b'a'), ('src', b'b')],
            [('src', b'a'), ('src/child.java', b'b')],
            [('dir//', b'')],
            [('src/NUL.java', b'a')],
            [('COM¹.java', b'a')],
            [('LPT9/readme', b'a')],
            [('CONIN$.txt', b'a')],
            [('src/AUX .java', b'a')],
            [('src/filename?.java', b'a')],
            [('src/filename<.java', b'a')],
            [('src/control\x01.java', b'a')],
        ]:
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                audit(fixture(rows))

    def test_explicit_directories_can_confirm_matching_implicit_parents(self):
        rows = [('src/main/java/Résumé.java', b'class Example {}'),
                ('src/main/java/', b''), ('src/', b''),
                ('src/main/java/COM10.java', b'class More {}'), ('src/main/', b'')]
        for archive_rows in (rows, list(reversed(rows))):
            with self.subTest(rows=archive_rows):
                result = audit(fixture(archive_rows))
                self.assertEqual(result['memberCount'], len(rows))
                self.assertEqual(result['javaFiles'], 2)
                self.assertTrue(result['memberIntegrityVerified'])
                self.assertFalse(result['readyForPublication'])
                by_path = {entry['path']: entry for entry in result['members']}
                self.assertEqual(by_path['src/main/java/Résumé.java']['sha256'],
                                 digest(b'class Example {}'))
                self.assertTrue(by_path['src/main/java/']['directory'])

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
