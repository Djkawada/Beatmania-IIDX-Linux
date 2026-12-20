#!/usr/bin/env python3
"""
Beatmania IIDX 33 (Sparkle Shower - LDJ-012-2026011300) Binary Patcher
---------------------------------------------------------------------
Applies essential patches to bm2dx.dll:
1. Profile RPC Verification Bypass (0x1809b8b1e):
   Prevents 'receiver returns failure' on IIDX33pc.get when server omits optional event nodes.
2. Music Getrank RPC Verification Bypass (0x1809c477d):
   Prevents network error on IIDX33music.getrank.
"""

import sys
import os
import shutil
import tempfile

def patch_bm2dx(dll_path):
    if not os.path.isfile(dll_path):
        print(f"Error: File not found: {dll_path}")
        return False

    with open(dll_path, "rb") as f:
        data = bytearray(f.read())

    # Validate offsets & bytes before modifying anything
    patches = [
        (10190622, b"\x75\x06", b"\x90\x90", "IIDX33pc.get verification check (0x1809b8b1e)"),
        (10238845, b"\x75\x06", b"\x90\x90", "IIDX33music.getrank verification check (0x1809c477d)"),
    ]

    to_apply = []
    for offset, expected, replacement, label in patches:
        if offset + len(expected) > len(data):
            print(f"[!] Error: File too small for {label} at offset {offset} (size={len(data)})")
            return False
        current = bytes(data[offset:offset + len(expected)])
        if current == expected:
            to_apply.append((offset, replacement, label))
        elif current == replacement:
            print(f"[*] {label} already patched.")
        else:
            print(f"[!] Error: Bytes mismatch for {label} at offset {offset} (found {current.hex()}, expected {expected.hex()})")
            return False

    if not to_apply:
        print("[✓] All patches are already applied; no changes written.")
        return True

    # Create backup if not already present
    backup_path = dll_path + ".bak"
    if not os.path.exists(backup_path):
        shutil.copyfile(dll_path, backup_path)
        print(f"[+] Backup created at: {backup_path}")

    for offset, replacement, label in to_apply:
        data[offset:offset + len(replacement)] = replacement
        print(f"[+] Patched {label} -> NOP NOP")

    # Atomic write in the same directory
    target_dir = os.path.dirname(os.path.abspath(dll_path))
    fd, tmp_path = tempfile.mkstemp(prefix=".bm2dx_patch_", dir=target_dir)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, dll_path)
    except Exception:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise

    print("[✓] All patches successfully applied to bm2dx.dll!")
    return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <path_to_bm2dx.dll>")
        sys.exit(1)
    ok = patch_bm2dx(sys.argv[1])
    sys.exit(0 if ok else 1)
