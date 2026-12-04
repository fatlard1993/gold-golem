#!/usr/bin/env python3
"""Generate Gold Golem's mod menu icon: the gold golem front-on and as big as
the icon holds, stood on grass under a daylight sky, hearts rising either side
of it as it mends whoever is hurt around it.

The golem is drawn from the mod's own Pandorical model and skin, the body the
game draws: every cube's front face is cut from the entity texture by box UV
and laid down far to near, three pixels to a model unit. Its arms sit behind
its body, as in the model, and the body, head and legs are rimmed so the arms
hold apart from them at 32px; its red eyes are picked out a step brighter for
the same reason. The hearts are vanilla's heart particle and the ground
vanilla's grass block, at whole-number scale.

Pure stdlib PNG reader and writer (zlib + struct) so it runs without Pillow,
the same script generated art approach as the rest of the suite. Deterministic:
re-running produces identical bytes. Source pixels are read straight out of the
vanilla Minecraft jar (and the mod's own textures) and scaled nearest
neighbour, never smoothed.

Usage: python3 generate_icon.py [path/to/minecraft.jar]
"""

import json
import glob
import os
import struct
import sys
import zipfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "src/main/resources/assets/gold-golem-justfatlard/icon.png")

CLEAR = (0, 0, 0, 0)
_JAR = None


def minecraft_version():
    """The version this mod targets, so the icon is cut from the same jar the
    mod is built against rather than whatever happens to be cached."""
    path = os.path.join(HERE, "gradle.properties")
    if not os.path.exists(path):
        return None
    for line in open(path):
        key, sep, value = line.partition("=")
        if sep and key.strip() == "minecraft_version":
            return value.strip()
    return None


def find_jar():
    """Loom caches the remapped Minecraft jars after a build; that is where the
    vanilla art comes from. Override with an argument or $MINECRAFT_JAR."""
    global _JAR
    if _JAR:
        return _JAR
    if len(sys.argv) > 1:
        _JAR = sys.argv[1]
        return _JAR
    if os.environ.get("MINECRAFT_JAR"):
        _JAR = os.environ["MINECRAFT_JAR"]
        return _JAR
    cache = os.path.expanduser("~/.gradle/caches/fabric-loom")
    names = ("minecraft-merged.jar", "minecraft-client.jar")
    found = []
    version = minecraft_version()
    if version:
        for name in names:
            found += glob.glob(os.path.join(cache, version, name))
    if not found:
        for name in names:
            found += glob.glob(os.path.join(cache, "*", name))
    if not found:
        sys.exit("no cached Minecraft jar found: build the mod once, "
                 "or pass a jar path as the first argument")
    _JAR = max(found, key=os.path.getmtime)
    return _JAR


def vanilla(name):
    """Read assets/minecraft/textures/<name> out of the vanilla jar."""
    with zipfile.ZipFile(find_jar()) as jar:
        return decode_png(jar.read("assets/minecraft/textures/" + name))


def decode_png(data):
    """Minimal PNG reader: no interlacing, every colour type and bit depth
    vanilla actually ships. Returns rows of RGBA tuples."""
    pos = 8
    idat = b""
    width = height = depth = ctype = None
    palette = trns = None
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        tag = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if tag == b"IHDR":
            width, height, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", body)
            assert interlace == 0, "interlaced PNG not supported"
        elif tag == b"PLTE":
            palette = body
        elif tag == b"tRNS":
            trns = body
        elif tag == b"IDAT":
            idat += body
        elif tag == b"IEND":
            break

    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    stride = (width * channels * depth + 7) // 8
    step = max(1, (channels * depth) // 8)
    raw = zlib.decompress(idat)
    out = bytearray(stride * height)
    prev = bytearray(stride)
    p = 0
    for y in range(height):
        filt = raw[p]
        p += 1
        line = bytearray(raw[p:p + stride])
        p += stride
        if filt == 1:
            for i in range(step, stride):
                line[i] = (line[i] + line[i - step]) & 0xFF
        elif filt == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif filt == 3:
            for i in range(stride):
                a = line[i - step] if i >= step else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif filt == 4:
            for i in range(stride):
                a = line[i - step] if i >= step else 0
                b = prev[i]
                c = prev[i - step] if i >= step else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
        out[y * stride:(y + 1) * stride] = line
        prev = line

    pixels = []
    if depth < 8:
        per = 8 // depth
        mask = (1 << depth) - 1
        for y in range(height):
            base = y * stride
            row = []
            for x in range(width):
                i = x * channels
                value = (out[base + i // per] >> (8 - depth * (i % per + 1))) & mask
                if ctype == 3:
                    r, g, b = palette[value * 3:value * 3 + 3]
                    a = trns[value] if trns and value < len(trns) else 255
                    row.append((r, g, b, a))
                else:
                    v = value * 255 // mask
                    row.append((v, v, v, 255))
            pixels.append(row)
        return pixels

    for y in range(height):
        base = y * stride
        row = []
        for x in range(width):
            i = base + x * channels
            if ctype == 6:
                row.append(tuple(out[i:i + 4]))
            elif ctype == 2:
                row.append((out[i], out[i + 1], out[i + 2], 255))
            elif ctype == 4:
                row.append((out[i], out[i], out[i], out[i + 1]))
            elif ctype == 0:
                row.append((out[i], out[i], out[i], 255))
            else:
                r, g, b = palette[out[i] * 3:out[i] * 3 + 3]
                a = trns[out[i]] if trns and out[i] < len(trns) else 255
                row.append((r, g, b, a))
        pixels.append(row)
    return pixels


def write_png(path, pixels):
    """pixels: rows of RGBA tuples."""
    height = len(pixels)
    width = len(pixels[0])
    raw = b"".join(b"\x00" + b"".join(bytes(px) for px in row) for row in pixels)

    def chunk(tag, body):
        c = tag + body
        return struct.pack(">I", len(body)) + c + struct.pack(">I", zlib.crc32(c))

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s (%dx%d)" % (path, width, height))


def scale(pixels, n):
    """Nearest neighbour only: these are pixel textures, never smooth them."""
    return [[px for px in row for _ in range(n)] for row in pixels for _ in range(n)]

def mod_texture(name):
    """Read one of the mod's own textures, under its assets/<id>/textures/."""
    with open(os.path.join(HERE, "src/main/resources/assets/gold-golem-justfatlard/textures/" + name), "rb") as f:
        return decode_png(f.read())


def paste(canvas, sprite, left, top):
    """Lay a sprite on the canvas, its transparent pixels left out."""
    for y, row in enumerate(sprite):
        for x, px in enumerate(row):
            if px[3] > 0 and 0 <= top + y < len(canvas) and 0 <= left + x < len(canvas[0]):
                canvas[top + y][left + x] = px


def crop(pixels, left, top, width, height):
    return [row[left:left + width] for row in pixels[top:top + height]]


def solid(width, height, colour):
    return [[colour] * width for _ in range(height)]


def outline(canvas, colour):
    """A one pixel rim round everything opaque, so a shape holds its edge when
    the mod menu draws the icon at 32px."""
    h, w = len(canvas), len(canvas[0])
    out = [row[:] for row in canvas]
    for y in range(h):
        for x in range(w):
            if canvas[y][x][3]:
                continue
            if any(0 <= y + dy < h and 0 <= x + dx < w and canvas[y + dy][x + dx][3]
                   for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                out[y][x] = colour
    return out




ASSETS = os.path.join(HERE, "src/main/resources/assets/gold-golem-justfatlard")
SKY = (0x78, 0xA7, 0xFF, 0xFF)
RIM = (0x14, 0x0E, 0x06, 0xFF)
EYE = (0xFF, 0x20, 0x30, 0xFF)


def front_view():
    """The golem seen straight from the front, one pixel to a model unit. Each
    cube shows its front face, which box UV puts at (u + depth, v + depth),
    width by height; mirrored cubes flip it. Cubes are laid down from the back
    so the nearer ones cover the rest. Returns the arms and the rest of it
    (head, body, legs) as two layers of the same size."""
    with open(os.path.join(ASSETS, "pandorical/entity_models/gold_golem.json")) as f:
        model = json.load(f)
    skin = mod_texture("entity/gold_golem.png")
    # Its eyes, two pixels each under its brow on the head's front face.
    for x in (92, 93, 98, 99):
        skin[37][x] = EYE
    faces = []
    for name, part in model["parts"].items():
        px, py, pz = part["pivot"]
        for cube in part["cubes"]:
            (ox, oy, oz), (w, h, d), (u, v) = cube["origin"], cube["size"], cube["uv"]
            face = crop(skin, u + d, v + d, w, h)
            if cube.get("mirror"):
                face = [row[::-1] for row in face]
            faces.append((-(pz + oz), px + ox, py + oy, face, name.endswith("arm")))
    faces.sort(key=lambda f: f[0])
    left = int(min(f[1] for f in faces))
    top = int(min(f[2] for f in faces))
    right = int(max(f[1] + len(f[3][0]) for f in faces))
    bottom = int(max(f[2] + len(f[3]) for f in faces))
    arms = [[CLEAR] * (right - left) for _ in range(bottom - top)]
    trunk = [[CLEAR] * (right - left) for _ in range(bottom - top)]
    for _, x, y, face, arm in faces:
        paste(arms if arm else trunk, face, int(x - left), int(y - top))
    return arms, trunk


def golem(n):
    """The golem at n pixels to a unit, its trunk rimmed over its arms."""
    arms, trunk = front_view()
    sprite = scale(arms, n)
    paste(sprite, outline(scale(trunk, n), RIM), 0, 0)
    return sprite


def build_icon():
    canvas = solid(128, 128, SKY)
    # Three to a unit is as big as it goes: 26 units wide, its crest a pixel
    # under the top edge and its feet in the grass.
    figure = [[CLEAR] * 128 for _ in range(128)]
    paste(figure, golem(3), 25, 1)
    paste(canvas, outline(figure, RIM), 0, 0)
    # Hearts rising up either side of it, staggered like particles drifting up.
    heart = outline(scale(vanilla("particle/heart.png"), 2), RIM)
    for x, y in ((5, 70), (10, 42), (4, 14), (107, 60), (104, 32), (110, 5)):
        paste(canvas, heart, x, y)
    # The grass it stands in, a row of grass blocks across the bottom.
    side = scale(vanilla("block/grass_block_side.png"), 2)
    ground = [[CLEAR] * 128 for _ in range(128)]
    for x in range(0, 128, 32):
        paste(ground, side, x, 116)
    paste(canvas, outline(ground, RIM), 0, 0)
    return canvas


if __name__ == "__main__":
    icon = build_icon()
    assert len(icon) == 128 and len(icon[0]) == 128, "mod menu icons are 128x128"
    write_png(OUT, icon)
