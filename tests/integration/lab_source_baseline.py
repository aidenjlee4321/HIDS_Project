"""Owner-approved lab archive plus per-process live preservation. Never product code.

The original lost-prefix failure remains historical evidence. This module writes
nothing and never falls back to archives when an in-run live prefix check fails.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
from source_preservation import require, verify_prefixes

ACCEPTED = Path('/opt/hids-audit-retention.dj1o4gi6/accepted-baseline.json')
ACCEPTED_SHA256 = 'a4b72dbe5cb77d97afb3637262a3d17e8f7a652727c8b6c9e1c7b770fa78cd9a'
_live = None


def private_bytes(path, *, owner=0, limit=65536):
    path = Path(path)
    directory = path.parent
    require(directory.resolve() == directory)
    d = directory.lstat()
    require(stat.S_ISDIR(d.st_mode) and d.st_uid == owner and not d.st_mode & 0o077)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
    try:
        before = os.fstat(fd)
        require(stat.S_ISREG(before.st_mode) and before.st_uid == owner and before.st_nlink == 1 and not before.st_mode & 0o077 and 0 <= before.st_size <= limit)
        parts = []; left = before.st_size
        while left:
            block = os.read(fd, min(left, 65536)); require(block)
            parts.append(block); left -= len(block)
        after = os.fstat(fd); named = path.lstat()
        require((after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns) == (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns))
        require(after.st_nlink == 1 and (named.st_dev, named.st_ino) == (before.st_dev, before.st_ino) and stat.S_ISREG(named.st_mode))
        return b''.join(parts)
    finally:
        os.close(fd)


def verify_archive(manifest, digest, *, owner=0):
    require(type(digest) is str and re.fullmatch('[0-9a-f]{64}', digest))
    raw = private_bytes(manifest, owner=owner)
    require(hashlib.sha256(raw).hexdigest() == digest)
    value = json.loads(raw)
    require(value['format'] == 'hids.lab.audit-baseline/1' and value['archive_directory'] == 'current-log-prefixes')
    rows = value['rows']; require(type(rows) is list and 1 <= len(rows) <= 16)
    names = set(); total = 0
    for row in rows:
        name = row['name']
        require(type(name) is str and re.fullmatch(r'audit\.log(?:\.[0-9]+)?', name) and name not in names); names.add(name)
        require(type(row['bytes']) is int and 0 <= row['bytes'] <= 64 * 1024 * 1024 and type(row['sha256']) is str and re.fullmatch('[0-9a-f]{64}', row['sha256']))
        total += row['bytes']; require(total <= 256 * 1024 * 1024)
        content = private_bytes(Path(manifest).parent / value['archive_directory'] / name, owner=owner, limit=64 * 1024 * 1024)
        require(len(content) == row['bytes'] and hashlib.sha256(content).hexdigest() == row['sha256'])
    return value


def capture_live(directory, *, owner=0):
    directory = Path(directory)
    require(directory.is_absolute() and directory.resolve() == directory)
    d = directory.lstat(); require(stat.S_ISDIR(d.st_mode) and d.st_uid == owner and not d.st_mode & 0o022)
    rows = []; total = 0
    entries = list(directory.iterdir()); require(len(entries) <= 256)
    for path in sorted(entries):
        if not re.fullmatch(r'audit\.log(?:\.[0-9]+)?', path.name): continue
        require(len(rows) < 16)
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
        try:
            before = os.fstat(fd)
            require(stat.S_ISREG(before.st_mode) and before.st_uid == owner and before.st_nlink == 1 and not before.st_mode & 0o027 and 0 <= before.st_size <= 64 * 1024 * 1024)
            total += before.st_size; require(total <= 256 * 1024 * 1024)
            digest = hashlib.sha256(); left = before.st_size
            while left:
                block = os.read(fd, min(left, 65536)); require(block); digest.update(block); left -= len(block)
            after = os.fstat(fd); named = path.lstat()
            require(after.st_nlink == 1 and after.st_size >= before.st_size and (named.st_dev, named.st_ino) == (before.st_dev, before.st_ino) and stat.S_ISREG(named.st_mode))
            rows.append(dict(path=str(path), inode=before.st_ino, bytes=before.st_size, sha256=digest.hexdigest()))
        finally:
            os.close(fd)
    verify_prefixes(rows, owner=owner)
    return rows


def verify_approved_sources():
    global _live
    value = verify_archive(ACCEPTED, ACCEPTED_SHA256)
    require(value['current_directory'] == '/var/log/audit')
    if _live is None:
        _live = capture_live(value['current_directory'])
    verify_prefixes(_live)
    return dict(accepted_manifest=str(ACCEPTED), sha256=ACCEPTED_SHA256, archive_files=len(value['rows']), live_prefixes=len(_live))
