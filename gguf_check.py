"""Check a local GGUF file's header and optional expected SHA-256."""
import argparse
import hashlib
from pathlib import Path
import re
import sys


def inspect(path, expected=None):
    """Return (version, bytes, sha256); raise on invalid file or mismatch."""
    with path.open("rb") as stream:
        header = stream.read(24)
        if len(header) != 24 or header[:4] != b"GGUF":
            raise ValueError("Not a GGUF file or the fixed header is incomplete.")
        # GGUF v3 supports both byte orders; v2 only uses little-endian.
        version_bytes = header[4:8]
        version = int.from_bytes(version_bytes, "little")
        if version_bytes == b"\x00\x00\x00\x03":
            version = 3
        if version not in (2, 3):
            raise ValueError(f"Unsupported GGUF version: {version}.")
        digest = hashlib.sha256(header)
        size = len(header)
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
            size += len(chunk)
    actual = digest.hexdigest()
    if expected is not None and actual != expected.lower():
        raise ValueError(f"SHA-256 mismatch. Computed: {actual}")
    return version, size, actual


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, help="Path to the downloaded file")
    parser.add_argument("--sha256", help="Expected SHA-256 from a trusted source")
    args = parser.parse_args(argv)
    if args.sha256 is not None and not re.fullmatch(r"[0-9a-fA-F]{64}", args.sha256):
        parser.error("--sha256 must be exactly 64 hexadecimal characters")
    try:
        version, size, digest = inspect(args.file, args.sha256)
    except (OSError, ValueError) as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1
    print(f"GGUF version: {version}\nSize: {size} bytes\nSHA-256: {digest}")
    print("Header: recognized (fixed header only).")
    if args.sha256 is None:
        print("Integrity: NOT VERIFIED (no expected SHA-256 supplied).")
    else:
        print("Integrity: VERIFIED against the supplied SHA-256.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
