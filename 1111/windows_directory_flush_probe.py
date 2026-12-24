"""Observation-only Windows directory flush probe.

Runs only on Windows. It creates a disposable temp directory and file,
flushes the file, probes a writable directory handle
(GENERIC_WRITE + FILE_FLAG_BACKUP_SEMANTICS + FlushFileBuffers), performs a
same-directory MoveFileExW(MOVEFILE_WRITE_THROUGH), and records Win32 errors.

A successful API call is an observation, not proof of power-loss durability
or a supported cross-filesystem contract. No volume-wide flush or admin API
is used. On non-Windows platforms the probe exits without importing WinDLL.
"""
from __future__ import annotations

import json
import os
import platform
import shutil
import sqlite3
import tempfile


def run_probe() -> dict:
    if os.name != "nt":
        return {
            "status": "SKIPPED_NON_WINDOWS",
            "os_name": os.name,
            "platform": platform.platform(),
            "observation_only": True,
            "power_loss_guarantee": "NOT_ESTABLISHED",
        }

    import ctypes
    from ctypes import wintypes

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    shell32 = ctypes.WinDLL("shell32", use_last_error=True)
    shell32.IsUserAnAdmin.restype = wintypes.BOOL
    GENERIC_WRITE = 0x40000000
    FILE_SHARE_READ = 0x00000001
    FILE_SHARE_WRITE = 0x00000002
    FILE_SHARE_DELETE = 0x00000004
    OPEN_EXISTING = 3
    FILE_FLAG_BACKUP_SEMANTICS = 0x02000000
    MOVEFILE_WRITE_THROUGH = 0x00000008
    INVALID_HANDLE_VALUE = ctypes.c_void_p(-1).value

    kernel32.CreateFileW.argtypes = (
        wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
        wintypes.LPVOID, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE,
    )
    kernel32.CreateFileW.restype = wintypes.HANDLE
    kernel32.FlushFileBuffers.argtypes = (wintypes.HANDLE,)
    kernel32.FlushFileBuffers.restype = wintypes.BOOL
    kernel32.CloseHandle.argtypes = (wintypes.HANDLE,)
    kernel32.CloseHandle.restype = wintypes.BOOL
    kernel32.MoveFileExW.argtypes = (wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD)
    kernel32.MoveFileExW.restype = wintypes.BOOL
    kernel32.GetVolumePathNameW.argtypes = (wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD)
    kernel32.GetVolumePathNameW.restype = wintypes.BOOL
    kernel32.GetVolumeInformationW.argtypes = (
        wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD,
        ctypes.POINTER(wintypes.DWORD), ctypes.POINTER(wintypes.DWORD),
        ctypes.POINTER(wintypes.DWORD), wintypes.LPWSTR, wintypes.DWORD,
    )
    kernel32.GetVolumeInformationW.restype = wintypes.BOOL

    def flush_directory(directory: str) -> dict:
        ctypes.set_last_error(0)
        handle = kernel32.CreateFileW(
            directory,
            GENERIC_WRITE,
            FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE,
            None,
            OPEN_EXISTING,
            FILE_FLAG_BACKUP_SEMANTICS,
            None,
        )
        if handle == INVALID_HANDLE_VALUE or handle is None:
            return {
                "open_success": False,
                "open_winerror": ctypes.get_last_error(),
                "flush_success": False,
                "flush_winerror": None,
            }
        try:
            ctypes.set_last_error(0)
            ok = bool(kernel32.FlushFileBuffers(handle))
            error = None if ok else ctypes.get_last_error()
            return {
                "open_success": True,
                "open_winerror": None,
                "flush_success": ok,
                "flush_winerror": error,
            }
        finally:
            kernel32.CloseHandle(handle)

    temp_directory = tempfile.mkdtemp(prefix="lihuo_win_dirflush_probe_")
    before_path = os.path.join(temp_directory, "before.tmp")
    after_path = os.path.join(temp_directory, "after.tmp")
    result = {
        "status": "OBSERVATION_ONLY",
        "os_name": os.name,
        "platform": platform.platform(),
        "windows_version": platform.version(),
        "python_version": platform.python_version(),
        "sqlite_runtime_version": sqlite3.sqlite_version,
        "sqlite_source_id": sqlite3.connect(":memory:").execute("SELECT sqlite_source_id()").fetchone()[0],
        "sqlite_compile_options": [row[0] for row in sqlite3.connect(":memory:").execute("PRAGMA compile_options")],
        "security_context": {
            "is_user_an_admin": bool(shell32.IsUserAnAdmin()),
            "interpretation": "IsUserAnAdmin reports whether the current token has enabled Administrators-group membership; false does not independently prove the process is non-elevated in every policy configuration."
        },
        "observation_only": True,
        "power_loss_guarantee": "NOT_ESTABLISHED",
        "admin_volume_flush_used": False,
    }
    try:
        volume_root = ctypes.create_unicode_buffer(32768)
        if kernel32.GetVolumePathNameW(temp_directory, volume_root, len(volume_root)):
            fs_name = ctypes.create_unicode_buffer(256)
            serial = wintypes.DWORD()
            max_component = wintypes.DWORD()
            flags = wintypes.DWORD()
            if kernel32.GetVolumeInformationW(
                volume_root.value, None, 0,
                ctypes.byref(serial), ctypes.byref(max_component),
                ctypes.byref(flags), fs_name, len(fs_name),
            ):
                result["volume"] = {
                    "root": volume_root.value,
                    "filesystem": fs_name.value,
                    "serial_number": int(serial.value),
                }
            else:
                result["volume"] = {"query_winerror": ctypes.get_last_error()}
        else:
            result["volume"] = {"query_winerror": ctypes.get_last_error()}

        with open(before_path, "wb") as handle:
            handle.write(b"1111 isolated Windows directory flush probe\n")
            handle.flush()
            try:
                os.fsync(handle.fileno())
                result["file_fsync"] = {"success": True, "winerror": None}
            except OSError as exc:
                result["file_fsync"] = {
                    "success": False,
                    "error_type": type(exc).__name__,
                    "errno": exc.errno,
                    "winerror": getattr(exc, "winerror", None),
                }

        result["directory_flush_after_create"] = flush_directory(temp_directory)

        ctypes.set_last_error(0)
        moved = bool(kernel32.MoveFileExW(
            before_path, after_path, MOVEFILE_WRITE_THROUGH
        ))
        result["move_file_ex_write_through"] = {
            "success": moved,
            "winerror": None if moved else ctypes.get_last_error(),
        }

        result["directory_flush_after_rename"] = flush_directory(temp_directory)
        if os.path.exists(after_path):
            os.remove(after_path)
        result["directory_flush_after_delete"] = flush_directory(temp_directory)

        observations = [
            result["directory_flush_after_create"],
            result["directory_flush_after_rename"],
            result["directory_flush_after_delete"],
        ]
        result["directory_flush_all_succeeded"] = all(
            item["open_success"] and item["flush_success"] for item in observations
        )
        result["interpretation"] = (
            "API observations only; not an official contract or power-loss certification."
        )
        return result
    finally:
        shutil.rmtree(temp_directory, ignore_errors=True)


if __name__ == "__main__":
    print(json.dumps(run_probe(), indent=2, sort_keys=True))
