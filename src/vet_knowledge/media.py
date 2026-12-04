from __future__ import annotations

import hashlib
import os
from pathlib import Path

from vet_knowledge.io import Diagnostic, InputError, JSONValue, open_regular

MAX_MEDIA_BYTES = 8 * 1024**3
CHUNK_BYTES = 1024**2
HEADER_BYTES = 64 * 1024
FORMATS = {
    "image/png": ("image", (".png",)),
    "image/jpeg": ("image", (".jpg", ".jpeg")),
    "image/webp": ("image", (".webp",)),
    "audio/wav": ("audio", (".wav",)),
    "audio/mpeg": ("audio", (".mp3",)),
    "video/mp4": ("video", (".mp4",)),
    "application/pdf": ("document", (".pdf",)),
}


def signature(mime: str, header: bytes, size: int) -> bool:
    if mime == "image/png":
        return (
            len(header) >= 33
            and header[:16] == b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
            and int.from_bytes(header[16:20]) > 0
            and int.from_bytes(header[20:24]) > 0
        )
    if mime == "image/jpeg":
        return len(header) >= 4 and header[:3] == b"\xff\xd8\xff" and header[3] not in (0, 0xFF)
    if mime == "image/webp":
        return (
            len(header) >= 20
            and header[:4] == b"RIFF"
            and header[8:12] == b"WEBP"
            and header[12:16] in (b"VP8 ", b"VP8L", b"VP8X")
            and int.from_bytes(header[4:8], "little") + 8 == size
        )
    if mime == "audio/wav":
        return (
            len(header) >= 36
            and header[:4] == b"RIFF"
            and header[8:16] == b"WAVEfmt "
            and int.from_bytes(header[4:8], "little") + 8 == size
            and int.from_bytes(header[16:20], "little") >= 16
        )
    if mime == "audio/mpeg":
        if header[:3] == b"ID3" and len(header) >= 10:
            return header[3] in (2, 3, 4) and all(b < 128 for b in header[6:10]) and size > 10
        return (
            len(header) >= 4
            and header[0] == 0xFF
            and header[1] & 0xE0 == 0xE0
            and header[1] & 0x18 != 0x08
            and header[1] & 0x06 != 0
            and header[2] & 0xF0 not in (0, 0xF0)
            and header[2] & 0x0C != 0x0C
        )
    if mime == "video/mp4":
        return (
            len(header) >= 16
            and header[4:8] == b"ftyp"
            and 16 <= int.from_bytes(header[:4]) <= size
            and header[8:12] in (b"isom", b"iso2", b"mp41", b"mp42", b"avc1", b"M4V ")
        )
    if mime == "application/pdf":
        return (
            len(header) >= 8
            and header[:5] == b"%PDF-"
            and header[5:8]
            in (b"1.0", b"1.1", b"1.2", b"1.3", b"1.4", b"1.5", b"1.6", b"1.7", b"2.0")
        )
    return False


def inspect_media(root: Path, path: str, kind: str, mime: str) -> dict[str, JSONValue]:
    expected_kind, extensions = FORMATS[mime]
    if kind != expected_kind or Path(path).suffix.lower() not in extensions:
        raise InputError(
            Diagnostic("media.type", path, "", "Natureza, extensão e MIME devem concordar")
        )
    digest = hashlib.sha256()
    size = 0
    header = b""
    with open_regular(root, path) as stream:
        if os.fstat(stream.fileno()).st_size > MAX_MEDIA_BYTES:
            raise InputError(Diagnostic("limit.media", path, "", "Tamanho de mídia excedido"))
        while block := stream.read(CHUNK_BYTES):
            size += len(block)
            if size > MAX_MEDIA_BYTES:
                raise InputError(Diagnostic("limit.media", path, "", "Tamanho de mídia excedido"))
            digest.update(block)
            if len(header) < HEADER_BYTES:
                header += block[: HEADER_BYTES - len(header)]
    if not signature(mime, header, size):
        raise InputError(
            Diagnostic("media.signature", path, "", "Cabeçalho incompatível com o MIME declarado")
        )
    return {"path": path, "mimeType": mime, "bytes": size, "sha256": digest.hexdigest()}
