#!/usr/bin/env python3
"""Lavender Bouquet — Termux: animated bouquet in the terminal. Pure Python, no dependencies.
Run: python lavender_bouquet.py   (Ctrl+C to stop)"""
TITLE = 'Lavender Bouquet — Termux'
COUNT = 11
PETAL_COUNT = 8
PETALS = [(160, 120, 255), (190, 150, 255), (130, 90, 230)]
CENTER = (240, 230, 255)
STEM = (46, 160, 80)
LEAF = (60, 190, 100)
WRAP = (240, 200, 120)
SPARK = (200, 210, 255)
MOON = False
BUTTERFLY = False
HEART = False
SEED = 13

import argparse, math, os, random, shutil, sys, time

def draw_signature(out):
    if not out.isatty():
        return
    cols, rows = shutil.get_terminal_size((80, 24))
    box = ["╭──────────╮", "│  RAFIxT  │", "╰──────────╯"]
    for i, line in enumerate(box):
        out.write(f"\033[{rows-2+i};{max(1, cols-12)}H{line}")

def main():
    ap = argparse.ArgumentParser(description=TITLE)
    ap.add_argument("--frames", type=int, default=0, help="stop after N frames (for testing)")
    args = ap.parse_args()
    rng = random.Random(SEED)
    flowers = []
    for i in range(COUNT):
        ang = (i / max(1, COUNT - 1) - 0.5) * 1.5
        flowers.append((ang, rng.uniform(0.82, 1.12), rng.uniform(0, 6.28)))
    sparkles = [(rng.random(), rng.random(), rng.uniform(0, 6.28)) for _ in range(46)]
    out = sys.stdout
    frame = 0
    try:
        out.write("\033[?1049h\033[?25l")
        while True:
            cols, rows = shutil.get_terminal_size((80, 24))
            W, H = max(30, cols - 2), max(18, rows - 2)
            grid = [[" "] * W for _ in range(H)]
            col = [[None] * W for _ in range(H)]
            t = frame / 24.0
            grow = min(1.0, frame / 70.0)
            cx, base_y = W / 2, H * 0.90
            def put(x, y, ch, c):
                xi, yi = int(round(x)), int(round(y))
                if 0 <= xi < W and 0 <= yi < H:
                    grid[yi][xi] = ch; col[yi][xi] = c
            for sx, sy, ph in sparkles:
                if math.sin(t * 1.7 + ph) > 0.55:
                    put(sx * W, sy * H * 0.8, "·", SPARK)
            if MOON:
                mx, my, mr = W * 0.82, H * 0.14, min(W, H) * 0.11
                for yy in range(H):
                    for xx in range(W):
                        d = math.hypot((xx - mx) / 2, yy - my)
                        d2 = math.hypot((xx - mx - mr * 1.1) / 2, yy - my - mr * 0.35)
                        if d < mr and d2 > mr * 0.92:
                            put(xx, yy, "●", (245, 240, 210))
            heads = []
            for ang, scale, ph in flowers:
                sway = math.sin(t * 1.1 + ph) * 1.6
                length = H * 0.50 * scale * grow
                hx = cx + math.sin(ang) * W * 0.30 + sway
                hy = base_y - length - math.cos(ang) * H * 0.16 + abs(ang) * H * 0.10
                heads.append((hx, hy, scale, ph))
                steps = int(length * 2)
                for s in range(steps + 1):
                    f = s / max(1, steps)
                    x = cx + (hx - cx) * f + math.sin(f * 3.1 + ph) * 0.7
                    y = base_y + (hy - base_y) * f
                    put(x, y, "│", STEM)
                    if 0.35 < f < 0.75 and s % 9 == 0:
                        side = 1 if (s // 9) % 2 else -1
                        for k in range(1, 5):
                            put(x + side * k, y - k * 0.45, "●", LEAF)
            # wrap / ribbon at the base
            for k in range(-6, 7):
                put(cx + k, base_y - 1, "═", WRAP)
                put(cx + k, base_y, "═", WRAP)
            for hx, hy, scale, ph in heads:
                bloom = grow * (0.92 + 0.08 * math.sin(t * 1.4 + ph))
                R = min(W, H) * 0.082 * scale * bloom
                if HEART:
                    for yy in range(int(hy - R * 1.3), int(hy + R * 1.5)):
                        for xx in range(int(hx - R * 2.4), int(hx + R * 2.4)):
                            nx, ny = (xx - hx) / (R * 1.9), (hy - yy) / (R * 1.15)
                            if (nx*nx + ny*ny - 0.55) ** 3 - nx*nx * ny**3 < 0:
                                put(xx, yy, "●", PETALS[0])
                    continue
                for p in range(PETAL_COUNT):
                    pa = p / PETAL_COUNT * math.tau + math.sin(t + ph) * 0.06
                    for s in range(1, 13):
                        f = s / 12
                        rr = R * f
                        width = math.sin(f * math.pi) * R * 0.30
                        for wside in (-1, 0, 1):
                            x = hx + math.cos(pa) * rr * 2 + math.cos(pa + 1.57) * width * wside
                            y = hy + math.sin(pa) * rr + math.sin(pa + 1.57) * width * wside * 0.5
                            c = PETALS[p % len(PETALS)]
                            put(x, y, "●", c)
                cr = max(1.2, R * 0.34)
                for yy in range(int(hy - cr), int(hy + cr) + 1):
                    for xx in range(int(hx - cr * 2), int(hx + cr * 2) + 1):
                        if math.hypot((xx - hx) / 2, yy - hy) < cr:
                            put(xx, yy, "●", CENTER)
            if BUTTERFLY:
                for i in range(3):
                    bx = W * (0.25 + 0.25 * i) + math.sin(t * 1.3 + i * 2.1) * W * 0.07
                    by = H * 0.24 + math.cos(t * 1.9 + i * 1.7) * H * 0.07
                    flap = abs(math.sin(t * 9 + i))
                    put(bx, by, "│", (240, 240, 255))
                    for side in (-1, 1):
                        for k in range(1, 4):
                            put(bx + side * k * (0.4 + flap), by - k * 0.4, "●", (170, 120, 255))
                            put(bx + side * k * (0.4 + flap), by + k * 0.35, "●", (255, 140, 220))
            pad_x = max(0, (cols - W) // 2); pad_y = max(0, (rows - H) // 2)
            buf = ["\033[H" + "\n" * pad_y]
            for yi in range(H):
                line = [" " * pad_x]; last = None
                for xi in range(W):
                    c = col[yi][xi]
                    if c != last:
                        line.append("\033[0m" if c is None else f"\033[38;2;{c[0]};{c[1]};{c[2]}m")
                        last = c
                    line.append(grid[yi][xi])
                line.append("\033[0m\033[K")
                buf.append("".join(line))
            out.write("\n".join(buf) + "\033[J")
            draw_signature(out)
            out.flush()
            frame += 1
            if args.frames and frame >= args.frames:
                break
            time.sleep(1 / 24)
    except KeyboardInterrupt:
        pass
    finally:
        out.write("\033[0m\033[?25h\033[?1049l"); out.flush()

if __name__ == "__main__":
    main()
