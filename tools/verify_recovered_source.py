#!/usr/bin/env python3
"""Read-only identity and member audit of Hearth and Haul's historical source archive."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import zipfile
import zlib

HISTORICAL_SOURCE_NAME = 'Backpacks-2.0.2.4-FINAL-SOURCE.zip'
HISTORICAL_SOURCE_BYTES = 3197981
HISTORICAL_SOURCE_SHA256 = 'd5798b9031fcf69412d1d1c08ce1a0f562b8cdd68465c11b92cd0327549c2052'
MAX_MEMBER_BYTES = 256 * 1024 * 1024
MAX_TOTAL_EXPANDED_BYTES = 512 * 1024 * 1024
MAX_MEMBERS = 20000
WINDOWS_RESERVED_NAMES = frozenset({'con', 'prn', 'aux', 'nul', 'conin$', 'conout$'}
                                   | {prefix + digit for prefix in ('com', 'lpt') for digit in '123456789¹²³'})


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def member_path(info):
    # Use the original filename: ZipInfo.filename may have truncated a NUL.
    path = info.orig_filename
    if not path or '\0' in path or '\\' in path or path.startswith('/'):
        raise ValueError('Unusable archive member path')
    raw = path.removesuffix('/') if info.is_dir() else path
    parts = raw.split('/')
    if any(not part or part in ('.', '..') or ':' in part or part.endswith((' ', '.')) for part in parts):
        raise ValueError('Unsafe or ambiguous archive member path: ' + path)
    for part in parts:
        stem = part.split('.', 1)[0].rstrip(' ').casefold()
        if stem in WINDOWS_RESERVED_NAMES or any(ord(char) < 32 or char in '<>:"|?*' for char in part):
            raise ValueError('Unsafe or ambiguous archive member path: ' + path)
    mode = (info.external_attr >> 16) & 0xffff
    kind = stat.S_IFMT(mode)
    if kind not in (0, stat.S_IFREG, stat.S_IFDIR):
        raise ValueError('Linked or nonregular archive member: ' + path)
    if kind == stat.S_IFDIR and not info.is_dir() or kind == stat.S_IFREG and info.is_dir():
        raise ValueError('Archive member type and path disagree: ' + path)
    return raw


def verify(stream, expected_bytes, expected_sha256):
    # Seal and inspect one bounded byte snapshot; never extract or run it.
    raw = stream.read(expected_bytes + 1)
    if len(raw) != expected_bytes or digest(raw) != expected_sha256:
        raise ValueError('Archive length or SHA-256 differs from the exact expected source identity')
    inventory = []
    seen = set()
    nodes = {}
    total = 0
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        entries = archive.infolist()
        if not entries or len(entries) > MAX_MEMBERS:
            raise ValueError('Empty or excessive archive inventory')
        for entry in entries:
            path = member_path(entry)
            key = path.casefold()
            if key in seen:
                raise ValueError('Duplicate or case-colliding archive member: ' + path)
            seen.add(key)
            # Register every implicit parent as well as explicit members.
            # A later explicit directory may confirm the same spelling/type.
            parts = path.split('/')
            parent = 0
            for index, part in enumerate(parts, 1):
                kind = 'directory' if entry.is_dir() or index < len(parts) else 'file'
                key = (parent, part.casefold())
                prior = nodes.get(key)
                if prior is None:
                    prior = (part, kind, len(nodes) + 1)
                    nodes[key] = prior
                elif prior[:2] != (part, kind):
                    raise ValueError('Case-aliased or conflicting archive member prefix: ' + path)
                parent = prior[2]
            if entry.flag_bits & 1:
                raise ValueError('Encrypted archive member cannot be independently checked: ' + path)
            total += entry.file_size
            if entry.file_size > MAX_MEMBER_BYTES or total > MAX_TOTAL_EXPANDED_BYTES:
                raise ValueError('Expanded archive inventory exceeds review bound')
            sha = hashlib.sha256()
            with archive.open(entry) as member:
                while chunk := member.read(1024 * 1024):
                    sha.update(chunk)
            inventory.append(dict(path=entry.orig_filename, bytes=entry.file_size,
                                  sha256=sha.hexdigest(), directory=entry.is_dir()))
    names = [row['path'] for row in inventory if not row['directory']]
    return dict(archiveIdentityVerified=True, memberIntegrityVerified=True,
                archiveBytes=len(raw), archiveSha256=digest(raw), memberCount=len(inventory),
                javaFiles=sum(n.endswith('.java') for n in names),
                gradleFiles=sum(n.rsplit('/', 1)[-1] in ('build.gradle', 'build.gradle.kts', 'settings.gradle', 'settings.gradle.kts') for n in names),
                resourceFiles=sum('/src/main/resources/' in '/' + n for n in names),
                noticeCandidates=[n for n in names if n.rsplit('/', 1)[-1].lower().startswith(('license', 'licence', 'notice', 'credits', 'attribution'))],
                members=inventory, reproducedBuild=False, nativeGameplayVerified=False, readyForPublication=False,
                scope='Archive bytes and complete member readback only; no extraction, code execution, redistribution approval, current build or gameplay proof')


def open_regular_archive(path):
    # lstat rejects named pipes, devices and final-component links before open.
    # Nonblocking and no-follow flags close the POSIX check/open race; validate
    # the actual descriptor again before giving any bytes to the verifier.
    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError('Archive input must be a regular file, not a link or special file')
    flags = os.O_RDONLY | getattr(os, 'O_BINARY', 0) | getattr(os, 'O_NONBLOCK', 0) | getattr(os, 'O_NOFOLLOW', 0)
    fd = os.open(path, flags)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError('Opened archive descriptor is not a regular file')
        stream = os.fdopen(fd, 'rb')
    except BaseException:
        os.close(fd)
        raise
    return stream


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    args = parser.parse_args()
    try:
        with open_regular_archive(args.archive) as stream:
            report = verify(stream, HISTORICAL_SOURCE_BYTES, HISTORICAL_SOURCE_SHA256)
    except (OSError, ValueError, zipfile.BadZipFile, RuntimeError, zlib.error) as error:
        parser.exit(1, f'Source audit refused: {error}\n')
    print(json.dumps(report, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
