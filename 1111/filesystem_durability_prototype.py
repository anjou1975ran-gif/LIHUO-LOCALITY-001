"""Test-only fsync-aware publication helpers for sealed backup artifacts.

The helpers separate SQLite's internal transaction durability from the
filesystem namespace durability needed when publishing files/directories.
They are not wired into canonical Runtime or backup code.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import os
import shutil
from typing import Iterable


@dataclass(frozen=True)
class DurabilityResult:
    status: str
    reasons: tuple[str, ...] = ()


def file_digest(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def directory_digest(path: str) -> str:
    entries = []
    for name in sorted(os.listdir(path)):
        full_path = os.path.join(path, name)
        if not os.path.isfile(full_path):
            raise ValueError("DIRECTORY_CONTAINS_NONFILE_ENTRY:" + name)
        entries.append((name, file_digest(full_path)))
    payload = "\n".join(name + ":" + digest for name, digest in entries)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def fsync_file(path: str) -> DurabilityResult:
    try:
        descriptor = os.open(path, os.O_RDONLY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
        return DurabilityResult("SYNCED")
    except OSError as exc:
        return DurabilityResult("HOLD", ("FILE_FSYNC_FAILED:" + type(exc).__name__,))


def fsync_directory(path: str) -> DurabilityResult:
    if os.name == "nt":
        return DurabilityResult("HOLD", ("DIRECTORY_FSYNC_UNSUPPORTED_ON_PLATFORM",))
    try:
        flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
        descriptor = os.open(path, flags)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
        return DurabilityResult("SYNCED")
    except OSError as exc:
        return DurabilityResult("HOLD", ("DIRECTORY_FSYNC_FAILED:" + type(exc).__name__,))


def _sync_directory_or_hold(path: str) -> DurabilityResult:
    result = fsync_directory(path)
    if result.status != "SYNCED":
        return DurabilityResult("HOLD", result.reasons)
    return result


def ensure_file_durable(destination_path: str, expected_digest: str) -> DurabilityResult:
    if not os.path.isfile(destination_path):
        return DurabilityResult("HOLD", ("PUBLISHED_FILE_MISSING",))
    try:
        if file_digest(destination_path) != expected_digest:
            return DurabilityResult("REJECTED", ("PUBLISHED_FILE_DIGEST_MISMATCH",))
    except OSError as exc:
        return DurabilityResult("HOLD", ("PUBLISHED_FILE_VERIFY_FAILED:" + type(exc).__name__,))
    synced = fsync_file(destination_path)
    if synced.status != "SYNCED":
        return synced
    parent = os.path.dirname(os.path.abspath(destination_path))
    synced = _sync_directory_or_hold(parent)
    if synced.status != "SYNCED":
        return synced
    return DurabilityResult("ALREADY_PUBLISHED")


def ensure_directory_durable(
    destination_directory: str, expected_digest: str,
) -> DurabilityResult:
    if not os.path.isdir(destination_directory):
        return DurabilityResult("HOLD", ("PUBLISHED_DIRECTORY_MISSING",))
    try:
        if directory_digest(destination_directory) != expected_digest:
            return DurabilityResult("REJECTED", ("PUBLISHED_DIRECTORY_DIGEST_MISMATCH",))
        for name in sorted(os.listdir(destination_directory)):
            synced = fsync_file(os.path.join(destination_directory, name))
            if synced.status != "SYNCED":
                return synced
    except OSError as exc:
        return DurabilityResult("HOLD", ("PUBLISHED_DIRECTORY_VERIFY_FAILED:" + type(exc).__name__,))
    synced = _sync_directory_or_hold(destination_directory)
    if synced.status != "SYNCED":
        return synced
    parent = os.path.dirname(os.path.abspath(destination_directory))
    synced = _sync_directory_or_hold(parent)
    if synced.status != "SYNCED":
        return synced
    return DurabilityResult("ALREADY_PUBLISHED")


def publish_file_durable(
    staging_path: str, destination_path: str, expected_digest: str,
) -> DurabilityResult:
    parent = os.path.dirname(os.path.abspath(destination_path))
    if os.path.exists(destination_path):
        synced = ensure_file_durable(destination_path, expected_digest)
        if synced.status != "ALREADY_PUBLISHED":
            return synced
        if os.path.exists(staging_path):
            if file_digest(staging_path) != expected_digest:
                return DurabilityResult("REJECTED", ("STAGING_FILE_DIGEST_MISMATCH",))
            os.unlink(staging_path)
            synced = _sync_directory_or_hold(parent)
            if synced.status != "SYNCED":
                return synced
        return DurabilityResult("ALREADY_PUBLISHED")

    if not os.path.isfile(staging_path):
        return DurabilityResult("REJECTED", ("STAGING_FILE_MISSING",))
    if file_digest(staging_path) != expected_digest:
        return DurabilityResult("REJECTED", ("STAGING_FILE_DIGEST_MISMATCH",))
    synced = fsync_file(staging_path)
    if synced.status != "SYNCED":
        return synced
    try:
        os.link(staging_path, destination_path)
    except FileExistsError:
        return publish_file_durable(staging_path, destination_path, expected_digest)
    except OSError as exc:
        return DurabilityResult("HOLD", ("FILE_LINK_PUBLISH_FAILED:" + type(exc).__name__,))

    synced = _sync_directory_or_hold(parent)
    if synced.status != "SYNCED":
        return synced
    try:
        os.unlink(staging_path)
    except OSError as exc:
        return DurabilityResult("HOLD", ("STAGING_FILE_CLEANUP_FAILED:" + type(exc).__name__,))
    synced = _sync_directory_or_hold(parent)
    if synced.status != "SYNCED":
        return synced
    return DurabilityResult("PUBLISHED")


def publish_directory_durable(
    staging_directory: str, destination_directory: str, expected_digest: str,
) -> DurabilityResult:
    parent = os.path.dirname(os.path.abspath(destination_directory))

    def verify_and_sync_existing():
        synced = ensure_directory_durable(destination_directory, expected_digest)
        if synced.status != "ALREADY_PUBLISHED":
            return synced
        if os.path.isdir(staging_directory):
            if directory_digest(staging_directory) != expected_digest:
                return DurabilityResult("REJECTED", ("STAGING_DIRECTORY_DIGEST_MISMATCH",))
            shutil.rmtree(staging_directory)
            synced_parent = _sync_directory_or_hold(parent)
            if synced_parent.status != "SYNCED":
                return synced_parent
        return DurabilityResult("ALREADY_PUBLISHED")

    if os.path.exists(destination_directory):
        return verify_and_sync_existing()
    if not os.path.isdir(staging_directory):
        return DurabilityResult("REJECTED", ("STAGING_DIRECTORY_MISSING",))
    if directory_digest(staging_directory) != expected_digest:
        return DurabilityResult("REJECTED", ("STAGING_DIRECTORY_DIGEST_MISMATCH",))

    try:
        staging_device = os.stat(staging_directory).st_dev
        parent_device = os.stat(parent).st_dev
        if staging_device != parent_device:
            return DurabilityResult("HOLD", ("CROSS_FILESYSTEM_RENAME_UNSUPPORTED",))
    except OSError as exc:
        return DurabilityResult("HOLD", ("FILESYSTEM_IDENTITY_CHECK_FAILED:" + type(exc).__name__,))

    for name in sorted(os.listdir(staging_directory)):
        synced_file = fsync_file(os.path.join(staging_directory, name))
        if synced_file.status != "SYNCED":
            return synced_file
    synced_staging_dir = _sync_directory_or_hold(staging_directory)
    if synced_staging_dir.status != "SYNCED":
        return synced_staging_dir

    try:
        os.rename(staging_directory, destination_directory)
    except FileExistsError:
        return verify_and_sync_existing()
    except OSError as exc:
        return DurabilityResult("HOLD", ("DIRECTORY_RENAME_FAILED:" + type(exc).__name__,))

    synced_parent = _sync_directory_or_hold(parent)
    if synced_parent.status != "SYNCED":
        return synced_parent
    return DurabilityResult("PUBLISHED")
