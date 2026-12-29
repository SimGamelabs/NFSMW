"""CI only: plain stand-in pictures for setup.ps1's optional sim_icon.png and sim_background.jpg."""
import struct, zlib


def png(w, h, colour):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    rows = (b"\0" + bytes(colour) * w) * h
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


open("sim_icon.png", "wb").write(png(256, 256, (0, 150, 220)))           # plain cyan
open("sim_background.jpg", "wb").write(png(320, 180, (30, 110, 60)))     # plain green; decoded by content
