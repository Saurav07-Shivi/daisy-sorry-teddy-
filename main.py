# sorry_teddy.py  ·  "Daisy" — a teddy made of sorry
# Python + pygame. Every letter you see is a real "sorry" in another language.
# by @arpita_techai  (Instagram: Arpita Tech AI)
#
# run:   pip install pygame numpy
#        python sorry_teddy.py
# keys:  R = replay   S = save screenshot   Esc = quit

import math, random, sys, asyncio
import numpy as np
import pygame

W, H = 900, 900
CW, CH = 9, 18                      # one text cell
COLS, ROWS = W // CW, H // CH
FPS = 60

SORRY = ["I'm sorry", "maaf kar do", "Sorry yaar", "lo siento", "je suis désolé", "es tut mir leid",
         "mi dispiace", "desculpa", "прости меня", "przepraszam", "özür dilerim", "maafkan aku",
         "patawad", "xin lỗi", "kshama karo", "mannichidu", "kshamisu", "amake khoma koro",
         "mala maaf kar", "mane maaf karje", "mainu maaf kar de", "aroha mai", "anteeksi", "förlåt",
         "undskyld", "signome", "slicha", "ana asif", "pardon", "het spijt me", "@arpita_techai"]

PURPLE, LAVENDER, CREAM = (122, 76, 194), (217, 196, 255), (255, 242, 226)
FUR, FUR_LIGHT, FUR_DARK = (168, 111, 69), (224, 173, 124), (90, 53, 32)
MUZZLE, NOSE, PINK = (242, 214, 179), (42, 22, 12), (246, 150, 220)


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


# ---------- the text: rows of sorrys that slowly drift ----------
def build_rows(font):
    rows = []
    for r in range(ROWS):
        line = ""
        while len(line) < 400:
            line += random.choice(SORRY) + " · "
        rows.append((font.render(line, True, (255, 255, 255)), random.uniform(0, 600), random.choice([-1, 1]) * random.uniform(8, 18)))
    return rows


def text_layer(rows, t):
    surf = pygame.Surface((W, H))
    for r, (img, off, speed) in enumerate(rows):
        surf.blit(img, (-(off + speed * t) % 600 - 300, r * CH))
    return surf


# ---------- shapes ----------
def heart_points(cx, cy, s):
    pts = []
    for i in range(80):
        a = i / 80 * 2 * math.pi
        x = 16 * math.sin(a) ** 3
        y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
        pts.append((cx + x * s, cy - y * s))
    return pts


def draw_envelope(surf, t):
    x, y, w, h = 120, 230, 660, 430
    pygame.draw.rect(surf, PURPLE, (x, y, w, h))
    pygame.draw.rect(surf, LAVENDER, (x, y, w, h), 14)
    pygame.draw.lines(surf, LAVENDER, False, [(x, y), (x + w / 2, y + h * 0.55), (x + w, y)], 12)
    pygame.draw.lines(surf, LAVENDER, False, [(x, y + h), (x + w / 2, y + h * 0.45), (x + w, y + h)], 12)
    pulse = 1 + 0.15 * max(math.exp(-((t - 2.8) / 0.12) ** 2), math.exp(-((t - 3.25) / 0.12) ** 2))
    pygame.draw.polygon(surf, (225, 168, 255), heart_points(x + w / 2, y + h * 0.55, 2.4 * pulse))
    big = pygame.font.Font(None, 170)
    dark = big.render("DAISY", True, (10, 4, 20)); label = big.render("DAISY", True, CREAM)
    box = label.get_rect(center=(x + w / 2, y + h - 85))
    for ox in (-6, 0, 6):
        for oy in (-6, 0, 6):
            surf.blit(dark, box.move(ox, oy))      # dark halo keeps the letters readable
    surf.blit(label, box)


def draw_teddy(surf, t):
    cx, cy = 450, 300                   # centre of the head
    beat = 1 + 0.06 * math.exp(-((t % 1.15) / 0.07) ** 2) + 0.04 * math.exp(-(((t % 1.15) - 0.22) / 0.07) ** 2)
    for sx in (-1, 1):                  # feet, ears
        pygame.draw.ellipse(surf, FUR, (cx + sx * 80 - 65, cy + 330, 130, 85))
        pygame.draw.circle(surf, FUR, (cx + sx * 105, cy - 100), 58)
        pygame.draw.circle(surf, MUZZLE, (cx + sx * 105, cy - 97), 32)
    pygame.draw.ellipse(surf, FUR, (cx - 150, cy + 80, 300, 310))       # body
    pygame.draw.ellipse(surf, FUR_LIGHT, (cx - 155, cy - 140, 310, 280))  # head
    pygame.draw.ellipse(surf, FUR, (cx - 150, cy - 130, 300, 270))
    pygame.draw.ellipse(surf, MUZZLE, (cx - 75, cy - 10, 150, 115))      # muzzle
    pygame.draw.ellipse(surf, NOSE, (cx - 26, cy + 5, 52, 40))
    for sx in (-1, 1):                  # eyes
        pygame.draw.ellipse(surf, NOSE, (cx + sx * 58 - 26, cy - 56, 52, 64))
        pygame.draw.circle(surf, (255, 255, 255), (cx + sx * 58 - 8, cy - 40), 10)
    pygame.draw.polygon(surf, PINK, heart_points(cx, cy + 250, 11.5 * beat))   # the heart
    for sx in (-1, 1):                  # paws on the heart
        pygame.draw.circle(surf, FUR, (cx + sx * 185, cy + 250), 44)
        pygame.draw.circle(surf, MUZZLE, (cx + sx * 185, cy + 253), 22)


# ---------- rows sliding out / in like a thread ----------
def slide_rows(scene, t, start, going_out):
    out = pygame.Surface((W, H))
    for r in range(ROWS):
        order = r if going_out else ROWS - 1 - r
        u = ease((t - start - order / ROWS * 1.6) / 0.8)
        d = 1 if r % 2 else -1
        dx = d * (u if going_out else 1 - u) ** 2 * W * 1.3
        out.blit(scene, (dx, r * CH), (0, r * CH, W, CH))
    return out


# ---------- the text takes the scene's colour; bright parts glow, dark parts become holes ----------
def colour_text(scene, txt):
    s = pygame.surfarray.array3d(scene).astype(np.float32) / 255
    x = pygame.surfarray.array3d(txt)[..., 0].astype(np.float32)[..., None] / 255
    lum = s @ np.array([0.3, 0.59, 0.11], np.float32)
    chroma = s / np.maximum(s.max(2, keepdims=True), 1e-3)
    bright = np.where(lum > 0.01, lum ** 2.2 * 2.4 + 0.06, 0)[..., None]
    thick = np.maximum(x, np.maximum(np.roll(x, 1, 0), np.roll(x, 1, 1)))   # bolder text where it's bright
    x2 = x + (thick - x) * np.clip(bright - 1.0, 0, 1)
    out = x2 * chroma * bright + x * np.array([0.05, 0.045, 0.08], np.float32)
    return pygame.surfarray.make_surface(np.clip(out * 255, 0, 255).astype(np.uint8))


# ---------- ascii outline: / \ | - ----------
def outline_cells(scene):
    a = pygame.surfarray.array3d(scene).sum(2).T > 30
    m = a[:ROWS * CH, :COLS * CW].reshape(ROWS, CH, COLS, CW).mean((1, 3))
    gy, gx = np.gradient(m)
    cells = []
    for r, c in zip(*np.nonzero(np.hypot(gx, gy) > 0.3)):
        ang = (math.degrees(math.atan2(-gy[r, c], gx[r, c] * 2)) + 180) % 180
        ch = "|" if 70 < ang < 110 else "-" if ang < 20 or ang > 160 else "/" if ang > 90 else "\\"
        cells.append((c, r, ch))
    return cells


async async def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Daisy")
    font = pygame.font.SysFont("consolas,dejavusansmono,couriernew", 14, bold=True)
    glyph_font = pygame.font.SysFont("consolas,dejavusansmono,couriernew", 17, bold=True)
    gold_font = pygame.font.SysFont("consolas,dejavusansmono,couriernew", 26, bold=True)
    rows = build_rows(font)
    clock, t0 = pygame.time.Clock(), pygame.time.get_ticks()
    glow = []                            # (phrase, x, y, born)

    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN and e.key == pygame.K_r:
                t0, glow = pygame.time.get_ticks(), []
            if e.type == pygame.KEYDOWN and e.key == pygame.K_s:
                pygame.image.save(screen, "sorry_teddy.png")
        t = (pygame.time.get_ticks() - t0) / 1000

        # 1) the scene in colour
        scene = pygame.Surface((W, H))
        if t < 6.2:
            draw_envelope(scene, t)
            if t > 4.0:
                scene = slide_rows(scene, t, 4.0, True)
        else:
            draw_teddy(scene, t)
            scene = slide_rows(scene, t, 6.2, False)

        # envelope types itself in, row by row
        if t < 2.4:
            pygame.draw.rect(scene, (0, 0, 0), (0, int(t / 2.4 * H), W, H))

        # 2) colour only the text: the shapes are made of sorrys
        frame = colour_text(scene, text_layer(rows, t))

        # 3) ascii outline
        for c, r, ch in outline_cells(scene):
            pygame.draw.rect(frame, (0, 0, 0), (c * CW, r * CH, CW, CH))
            frame.blit(glyph_font.render(ch, True, LAVENDER), (c * CW, r * CH - 1))

        # 4) once the teddy is knitted, sorrys light up inside the heart
        if t > 8.5 and (not glow or t - glow[-1][3] > 1.0):
            a = random.uniform(0, 2 * math.pi); rr = random.uniform(0, 70)
            glow.append((random.choice(SORRY[:-1]), 450 + math.cos(a) * rr * 1.6, 520 + math.sin(a) * rr, t))
        for phrase, x, y, born in glow[-4:]:
            k = t - born
            if k > 0.9: continue
            on = 0 if 0.1 < k < 0.2 else 1           # blink
            img = gold_font.render(phrase, True, (255, 214, 140))
            box = img.get_rect(center=(x, y - 20 * ease(k / 0.3)))
            if on:
                pygame.draw.rect(frame, (16, 8, 26), box.inflate(24, 12), border_radius=12)
                frame.blit(img, box)

        screen.blit(frame, (0, 0))
        pygame.display.flip()
        clock.tick(FPS)
        await asyncio.sleep(0)


if __name__ == "__main__":
    asyncio.run(main())
