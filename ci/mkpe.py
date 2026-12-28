"""A stand-in Speed.exe for tests: a minimal PE file whose only content is one 64x64 icon (our own, a green square)."""
import struct, sys

def build():
    w = h = 64
    pixels = bytes((0x30, 0xD0, 0x20, 0xFF)) * (w * h)   # BGRA
    mask = bytes(((w + 31) // 32 * 4) * h)
    icon = struct.pack("<IiiHHIIiiII", 40, w, h * 2, 1, 32, 0, len(pixels), 0, 0, 0, 0) + pixels + mask
    group = struct.pack("<HHH", 0, 1, 1) + struct.pack("<BBBBHHIH", w, h, 0, 0, 1, 32, len(icon), 1)
    rva = 0x1000
    def directory(entries):
        return struct.pack("<IIHHHH", 0, 0, 0, 0, 0, len(entries)) + b"".join(struct.pack("<II", i, o) for i, o in entries)
    sub = 0x80000000
    # root(32 bytes), type dirs(24 each), language dirs(24 each), data entries(16 each), data
    res = directory([(3, sub | 32), (14, sub | 56)])
    res += directory([(1, sub | 80)]) + directory([(1, sub | 104)])
    res += directory([(1033, 128)]) + directory([(1033, 144)])
    res += struct.pack("<IIII", rva + 160, len(icon), 0, 0)
    res += struct.pack("<IIII", rva + 160 + len(icon), len(group), 0, 0)
    res += icon + group
    raw = 0x200
    dos = b"MZ".ljust(0x3C, b"\0") + struct.pack("<I", 0x40)
    coff = b"PE\0\0" + struct.pack("<HHIIIHH", 0x14C, 1, 0, 0, 0, 224, 0x102)
    optional = bytearray(224)
    struct.pack_into("<H", optional, 0, 0x10B)
    struct.pack_into("<II", optional, 96 + 16, rva, len(res))
    section = b".rsrc\0\0\0" + struct.pack("<IIIIIIHHI", len(res), rva, len(res), raw, 0, 0, 0, 0, 0x40000040)
    return (dos + coff + bytes(optional) + section).ljust(raw, b"\0") + res

if __name__ == "__main__":
    open(sys.argv[1], "wb").write(build())
