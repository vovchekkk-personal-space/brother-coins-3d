import functools
import http.server
import os
import struct
import zlib

ROOT = os.path.dirname(os.path.abspath(__file__))


class GameRequestHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()


def make_game_icon_png(path: str) -> None:
    w, h = 128, 128
    rows = []
    for y in range(h):
        row = bytearray([0])
        for x in range(w):
            r, g, b, a = 15, 23, 42, 255
            dx = x - 64
            dy = y - 64
            dist2 = dx * dx + dy * dy
            if dist2 <= 46 * 46:
                r, g, b = 250, 204, 21
                if dist2 >= 39 * 39:
                    r, g, b = 217, 119, 6
                elif 56 <= x <= 72 and 42 <= y <= 86:
                    r, g, b = 254, 240, 138
            if (x - 94) ** 2 + (y - 34) ** 2 <= 18 ** 2:
                r, g, b = 244, 63, 94
                if (x - 89) ** 2 + (y - 31) ** 2 <= 3 ** 2 or (x - 99) ** 2 + (y - 31) ** 2 <= 3 ** 2:
                    r, g, b = 255, 255, 255
            row.extend((r, g, b, a))
        rows.append(bytes(row))
    raw = b"".join(rows)

    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    idat = zlib.compress(raw, 9)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main() -> None:
    icon_path = os.path.join(ROOT, "icon.png")
    make_game_icon_png(icon_path)
    handler = functools.partial(GameRequestHandler, directory=ROOT)
    server = http.server.ThreadingHTTPServer(("0.0.0.0", 8789), handler)
    print("Brother & Coins server listening on http://0.0.0.0:8789/", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
