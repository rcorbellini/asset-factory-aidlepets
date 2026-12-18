"""Prévia nativa de uma cena modular. A gravação usa a mesma simulação do teclado."""

import itertools
import json
import math
import os
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageOps

from asset_factory import NEAREST

# Explorador original, com capuz de raposa, lenço turquesa e botas.
FOX = [
    "...##.......##...",
    "...#o#.....#o#...",
    "...#yo#####oy#...",
    "...#oroooooro#...",
    "..#roooyyoooor#..",
    ".#rooyyyyyyyoor#.",
    ".#ooyyoooooyyoo#.",
    ".#roorrrrrrrroo#.",
    ".#rrwwwwwwwwwrr#.",
    ".#rwbbwwwwwbbwr#.",
    ".#rwbBwwbwwbBwr#.",
    "..#wwwwrrrwwww#..",
    "...##wwwwwww##...",
    "...#ttttTtttt#...",
    "..#r##TTTTT##r#..",
    "..#w#ottttto#w#..",
    "..###orrrrro###..",
    "....#bbbbbbb#....",
    "....#rr###rr#....",
    "....###...###....",
]
COLORS = dict(
    zip(
        "#orywbBtT",
        [
            "#251d2a",
            "#ee6523",
            "#8b3723",
            "#ffae3c",
            "#fff0c5",
            "#25192c",
            "#fdfbf2",
            "#136377",
            "#57e5d2",
        ],
    )
)


def actor_frame(step):
    im = Image.new("RGBA", (21, 23))
    draw = ImageDraw.Draw(im)
    for y, row in enumerate(FOX):
        for x, k in enumerate(row):
            if k == ".":
                continue
            lift = int(y >= 17 and ((x < 8 and step == 1) or (x >= 8 and step == 3)))
            draw.point((x + 2, y + 2 - lift), COLORS[k])
    draw.line([(5, 15), (2, 16), (0, 15 + step % 2)], fill=COLORS["t"], width=2)
    return im.resize((42, 46), NEAREST)


def prepare_frames(folder, scene):
    for n in range(4):
        actor_frame(n).save(folder / f"walk-{n}.png")
    water = Image.open(folder / "water.png").convert("RGBA")
    if not water.getbbox():
        return
    l, t, r, b = water.getbbox()
    water = water.crop((l, t, r, b))
    source = np.asarray(water)
    y, x = np.indices(source.shape[:2], dtype=np.float32)
    a, c, d, e = scene["falls"]
    falls = (x + l >= a) & (x + l < d) & (y + t >= c) & (y + t < e)
    scene["stream"] = {"origin": [l, t], "frames": 16, "fps": 8}
    for frame in range(16):
        phase = frame * math.tau / 16
        u = x + 1.3 * np.sin(y * 0.31 - phase) * np.cos(x * 0.12 + phase)
        v = y + np.sin(x * 0.18 + y * 0.27 - phase)
        if surf := scene.get("surf"):
            # A frente da onda avança mais no raso e recua no mesmo ciclo.
            v += surf * np.sin(phase - x * 0.035) * (y / water.height) ** 2
        v[falls] = c - t + (y[falls] + t - c - frame * 2) % max(1, e - c)
        pixels = cv2.remap(
            source, u, v, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REFLECT
        )
        outside = pixels[:, :, 3] == 0
        pixels[outside] = source[outside]
        pixels[:, :, 3] = source[:, :, 3]
        crest = np.maximum(
            0,
            np.sin(0.29 * x + 0.52 * y - phase) * np.cos(0.13 * x - 0.2 * y + phase)
            - 0.89,
        )
        pixels[:, :, :3] = np.clip(pixels[:, :, :3] + crest[:, :, None] * 600, 0, 255)
        tile = Image.fromarray(pixels)
        draw = ImageDraw.Draw(tile)
        for i in range(32):
            px = (37 * i + 23) % tile.width
            py = (71 * i + 15) % tile.height
            if source[py, px, 3] and (frame + i * 7) % 16 < 4:
                n = (frame + i * 7) % 16
                draw.line((px - n, py, px + n, py), fill="#fff8cd")
                if n == 2:
                    draw.line((px, py - 2, px, py + 2), fill="#fffce1")
        tile.putalpha(water.getchannel("A"))
        tile.paste(
            (0, 0, 0, 0), mask=tile.getchannel("A").point(lambda v: 255 if not v else 0)
        )
        tile.save(folder / f"stream-{frame:02}.png")


class World:
    def __init__(self, folder):
        self.folder = Path(folder)
        self.data = json.loads((self.folder / "scene.json").read_text())
        self.x, self.y = self.data["spawn"]
        self.time = 0
        self.distance = 0
        self.facing = 1
        self.picked = {}
        self.images = {}
        self.base = Image.new("RGBA", tuple(self.data["size"]))
        for layer in self.data["layers"]:
            self.base.alpha_composite(self.image(layer))
        self.instances = self.data["instances"]
        self.objects = self.data["assets"]
        shadows = Image.new("RGBA", self.base.size)
        brush = ImageDraw.Draw(shadows)
        for name, x, y in self.instances:
            rx, ry = self.objects[name]["radius"]
            brush.ellipse(
                (x - rx - 3, y - ry, x + rx + 6, y + ry + 2), fill=(20, 25, 39, 95)
            )
            if "crown" in self.objects[name]:
                brush.ellipse(
                    (x - rx * 2, y - ry - 2, x + rx * 3, y + ry * 2 + 5),
                    fill=(13, 36, 38, 84),
                )
        from PIL import ImageFilter

        self.base.alpha_composite(shadows.filter(ImageFilter.GaussianBlur(2)))
        contact = Image.new("RGBA", self.base.size)
        brush = ImageDraw.Draw(contact)
        for name, x, y in self.instances:
            rx, ry = self.objects[name]["radius"]
            brush.ellipse((x - rx, y - ry, x + rx, y + ry), fill=(25, 20, 29, 145))
        self.base.alpha_composite(contact.filter(ImageFilter.GaussianBlur(1)))
        self.stream = self.data.get("stream")

    def image(self, name):
        if name not in self.images:
            self.images[name] = Image.open(self.folder / (name + ".png")).convert(
                "RGBA"
            )
        return self.images[name]

    def blocked(self, x, y):
        w, h = self.base.size
        if not (14 <= x < w - 14 and 36 <= y < h - 12):
            return True
        if self.image(self.data["collision"]).getpixel((round(x), round(y)))[0] == 0:
            return True
        for name, px, py in self.instances:
            rx, ry = self.objects[name]["radius"]
            if ((px - x) / (rx + 5)) ** 2 + ((py - y) / (ry + 3)) ** 2 < 1:
                return True
        return False

    def harvest(self):
        for i, (name, x, y) in enumerate(self.instances):
            if (
                self.objects[name].get("interact") == "harvest"
                and math.hypot(self.x - x, self.y - y) <= 40
                and self.time - self.picked.get(i, -10) >= 6
            ):
                self.picked[i] = self.time
                return True
        return False

    def move(self, dx, dy, dt):
        self.time += dt
        if dx:
            self.facing = 1 if dx > 0 else -1
        n = max(1, math.ceil(math.hypot(dx, dy) / 2))
        for _ in range(n):
            old = (self.x, self.y)
            if not self.blocked(self.x + dx / n, self.y):
                self.x += dx / n
            if not self.blocked(self.x, self.y + dy / n):
                self.y += dy / n
            self.distance += math.dist(old, (self.x, self.y))

    def frame(self):
        out = self.base.copy()
        t = self.time
        if self.stream:
            slot = int(t * self.stream["fps"]) % self.stream["frames"]
            out.alpha_composite(
                self.image(f"stream-{slot:02}"), tuple(self.stream["origin"])
            )
        px, py = round(self.x), round(self.y)
        draw = ImageDraw.Draw(out, "RGBA")
        entities = [(y, i, name, x) for i, (name, x, y) in enumerate(self.instances)]
        entities.append((py, len(entities), None, px))
        for y, i, name, x in sorted(entities):
            if name is None:
                step = int(self.distance / 6) % self.data["actor"]["frames"]
                ax, ay = self.data["actor"]["anchor"]
                sprite = self.image(f"walk-{step}")
                if self.facing < 0:
                    sprite = ImageOps.mirror(sprite)
                shadow = Image.new("RGBA", (30, 10))
                ImageDraw.Draw(shadow).ellipse((0, 0, 29, 9), fill=(25, 18, 35, 110))
                out.alpha_composite(shadow, (x - 15, y - 6))
                out.alpha_composite(sprite, (x - ax, y - ay - step % 2))
                continue
            spec = self.objects[name]
            ax, ay = spec["anchor"]
            left, top = x - ax, y - ay
            if "crown" in spec:
                wave = round(math.sin(t * 2 + i) * 1.3)
                out.alpha_composite(
                    self.image(name + "-base"), (left, top + spec["crown"])
                )
                crown = self.image(name + "-crown")
                if py < y and left - 8 < px < left + crown.width + 8 and py > top:
                    crown = crown.copy()
                    crown.putalpha(crown.getchannel("A").point(lambda a: a * 0.62))
                out.alpha_composite(crown, (left + wave, top))
            else:
                obj = self.image(name)
                age = t - self.picked.get(i, -10)
                if age < 6:
                    obj = self.image(name + "-empty")
                    if age < 0.9:
                        left += round(2 * math.sin(age * 25))
                out.alpha_composite(obj, (left, top))
                if age < 1.3:
                    cy = y - 44 - round(age * 21)
                    for j in (-5, 1, 6):
                        ny = cy + (5 if j == 1 else 0)
                        draw.ellipse(
                            (x + j - 3, ny - 3, x + j + 3, ny + 3),
                            fill="#8b233e",
                            outline="#401935",
                        )
                        draw.point((x + j - 1, ny - 1), fill="#ffebb9")
                    draw.line((x, cy - 3, x + 5, cy - 9), fill="#bbef6b", width=3)
        return out.convert("RGB")


def demo(world, destination):
    import imageio_ffmpeg as ff

    fps = 24
    size = world.base.size
    pipe = ff.write_frames(
        str(destination),
        size,
        fps=fps,
        codec="libx264",
        quality=8,
        macro_block_size=1,
        output_params=["-movflags", "+faststart"],
    )
    pipe.send(None)
    try:
        route = world.data["route"]
        for start, end in itertools.pairwise(route):
            distance = math.dist(start, end)
            steps = round(fps * distance / 68) if distance else 40
            if not distance:
                world.harvest()
            for k in range(1, steps + 1):
                x, y = [a + (b - a) * k / steps for a, b in zip(start, end)]
                world.move(x - world.x, y - world.y, 1 / fps)
                pipe.send(world.frame().tobytes())
    finally:
        pipe.close()


def play(folder):
    os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
    import pygame as pg

    world = World(folder)
    pg.display.init()
    screen = pg.display.set_mode(world.base.size, pg.SCALED)
    pg.display.set_caption(
        "Bosque • Setas ou WASD para andar • Espaço para colher • Esc para sair"
    )
    clock = pg.time.Clock()
    try:
        while True:
            dt = min(0.08, clock.tick(60) / 1000)
            for event in pg.event.get():
                if (
                    event.type == pg.QUIT
                    or event.type == pg.KEYDOWN
                    and event.key == pg.K_ESCAPE
                ):
                    return
                if event.type == pg.KEYDOWN and event.key == pg.K_SPACE:
                    world.harvest()
            keys = pg.key.get_pressed()
            vx = int(keys[pg.K_RIGHT] or keys[pg.K_d]) - int(
                keys[pg.K_LEFT] or keys[pg.K_a]
            )
            vy = int(keys[pg.K_DOWN] or keys[pg.K_s]) - int(
                keys[pg.K_UP] or keys[pg.K_w]
            )
            speed = dt * 85 / max(1, math.hypot(vx, vy))
            world.move(vx * speed, vy * speed, dt)
            screen.blit(
                pg.image.frombytes(world.frame().tobytes(), world.base.size, "RGB"),
                (0, 0),
            )
            pg.display.flip()
    finally:
        pg.display.quit()
