#!/usr/bin/env python3
"""Brewed to Perfection: a sleepy owl barista's first latte art.

Pure-stdlib procedural illustration.  The scene is rasterised at twice the
final size (span-filled ellipses, polygons and stamped strokes) and then
box-downsampled to 1024x1024, which gives clean anti-aliased edges without
Pillow or any other third-party package.  The PNG is encoded by hand with
zlib/struct and written to $MAKEFUN_OUTPUT_DIR/entry.png (default /output).
"""

import math
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

W = H = 1024
SS = 2                      # supersampling factor
CW, CH = W * SS, H * SS    # canvas size


def rgb(hexstr):
    h = hexstr.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


# --- palette: warm morning cafe -------------------------------------------
CREAM = rgb("#fff3dd")
WALL_TOP = rgb("#f9dcb4")
WALL_BOT = rgb("#f2bd8d")
SKY = rgb("#ffe9b8")
SUN = rgb("#ffb84d")
TEAL = rgb("#2e7d7b")
TEAL_D = rgb("#1f5c5e")
TEAL_L = rgb("#57a8a0")
WOOD = rgb("#b5763f")
WOOD_D = rgb("#8f5527")
WOOD_L = rgb("#cd9054")
OWL = rgb("#8a5a33")
OWL_D = rgb("#6b4122")
OWL_L = rgb("#a97a4b")
FACE = rgb("#f7e3c0")
BELLY = rgb("#fbeed3")
AMBER = rgb("#f2a93b")
INK = rgb("#33241a")
PINK = rgb("#f2a49a")
BEAK = rgb("#f08a2e")
CORAL = rgb("#e4573d")
CORAL_D = rgb("#c23e28")
COFFEE = rgb("#5a3220")
COFFEE_L = rgb("#7a4a2c")
FOAM = rgb("#fff6e6")
STEEL = rgb("#c9d4d8")
STEEL_D = rgb("#8fa3ab")
STEEL_L = rgb("#eef4f6")
WHITE = rgb("#ffffff")


class Canvas:
    def __init__(self):
        self.px = bytearray(CW * CH * 3)

    def span(self, y, x0, x1, color):
        if y < 0 or y >= CH:
            return
        x0 = max(0, int(x0))
        x1 = min(CW - 1, int(x1))
        if x1 < x0:
            return
        row = (y * CW + x0) * 3
        n = x1 - x0 + 1
        self.px[row:row + n * 3] = bytes(color) * n

    def rect(self, x, y, w, h, color):
        x0, y0 = int(x * SS), int(y * SS)
        x1, y1 = int((x + w) * SS) - 1, int((y + h) * SS) - 1
        for yy in range(max(0, y0), min(CH, y1 + 1)):
            self.span(yy, x0, x1, color)

    def gradient(self, y0, y1, top, bot):
        for yy in range(int(y0 * SS), min(CH, int(y1 * SS))):
            t = (yy / SS - y0) / max(1.0, y1 - y0)
            c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
            self.span(yy, 0, CW - 1, c)

    def ellipse(self, cx, cy, rx, ry, color, rot=0.0):
        """Filled ellipse, optionally rotated (degrees)."""
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        a = math.radians(rot)
        ca, sa = math.cos(a), math.sin(a)
        ext_y = math.sqrt((rx * sa) ** 2 + (ry * ca) ** 2)
        # ((x*ca + y*sa)/rx)^2 + ((-x*sa + y*ca)/ry)^2 <= 1  -> quadratic in x
        A = (ca / rx) ** 2 + (sa / ry) ** 2
        for yy in range(int(cy - ext_y), int(cy + ext_y) + 1):
            dy = yy - cy
            B = 2 * dy * (ca * sa / rx ** 2 - sa * ca / ry ** 2)
            C = (dy * sa / rx) ** 2 + (dy * ca / ry) ** 2 - 1
            disc = B * B - 4 * A * C
            if disc < 0:
                continue
            root = math.sqrt(disc)
            self.span(yy, cx + (-B - root) / (2 * A),
                      cx + (-B + root) / (2 * A), color)

    def polygon(self, pts, color):
        pts = [(x * SS, y * SS) for x, y in pts]
        ys = [p[1] for p in pts]
        for yy in range(max(0, int(min(ys))), min(CH, int(max(ys)) + 1)):
            nodes = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    nodes.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.span(yy, nodes[i], nodes[i + 1], color)

    def stroke(self, pts, width, color):
        """Thick polyline made of stamped discs (round caps/joins)."""
        r = width / 2.0
        step = max(1.0, width / 3.0)
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            dist = math.hypot(x1 - x0, y1 - y0)
            n = max(1, int(dist / step))
            for k in range(n + 1):
                t = k / n
                self.ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                             r, r, color)

    def bezier(self, p0, p1, p2, p3, n=40):
        pts = []
        for i in range(n + 1):
            t = i / n
            u = 1 - t
            pts.append((
                u ** 3 * p0[0] + 3 * u * u * t * p1[0]
                + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
                u ** 3 * p0[1] + 3 * u * u * t * p1[1]
                + 3 * u * t * t * p2[1] + t ** 3 * p3[1]))
        return pts

    def arc(self, cx, cy, rx, ry, a0, a1, width, color, n=48):
        pts = [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
                cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
               for i in range(n + 1)]
        self.stroke(pts, width, color)


def heart_points(cx, cy, size, rot_deg, squash_right=0.52, yscale=1.0):
    """A hilariously crooked heart: one fat lobe, one apologetic lobe."""
    pts = []
    a = math.radians(rot_deg)
    ca, sa = math.cos(a), math.sin(a)
    for i in range(90):
        t = 2 * math.pi * i / 90
        x = 16 * math.sin(t) ** 3
        y = (13 * math.cos(t) - 5 * math.cos(2 * t)
             - 2 * math.cos(3 * t) - math.cos(4 * t))
        if x > 0:
            x *= squash_right          # the right lobe never woke up
            y = y * 0.82 - 1.2
        else:
            x *= 1.12
        x, y = x * size / 16.0, -y * size / 16.0 * yscale
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return pts


def draw(c):
    # ---- cafe wall, morning window, light -------------------------------
    c.gradient(0, 1024, WALL_TOP, WALL_BOT)
    # arched window (left)
    c.polygon([(78, 470), (78, 210)] +
              [(222 + 144 * math.cos(math.radians(180 - 180 * i / 24)),
                210 - 140 * math.sin(math.radians(180 - 180 * i / 24)))
               for i in range(25)] + [(366, 470)], WOOD_D)
    c.polygon([(94, 456), (94, 214)] +
              [(222 + 128 * math.cos(math.radians(180 - 180 * i / 24)),
                214 - 124 * math.sin(math.radians(180 - 180 * i / 24)))
               for i in range(25)] + [(350, 456)], SKY)
    c.ellipse(150, 190, 46, 46, SUN)                    # sleepy sun
    c.ellipse(138, 182, 6, 8, WOOD_D)
    c.ellipse(164, 182, 6, 8, WOOD_D)
    c.arc(151, 196, 16, 12, 20, 160, 5, WOOD_D)         # its tiny smile
    c.ellipse(292, 392, 46, 17, WHITE)                  # clouds
    c.ellipse(322, 380, 32, 15, WHITE)
    c.rect(214, 92, 14, 364, WOOD_D)                    # muntins
    c.rect(94, 300, 256, 12, WOOD_D)

    # ---- menu board + shelf (right, kept quiet) --------------------------
    c.rect(742, 66, 222, 196, WOOD_D)
    c.rect(756, 80, 194, 168, TEAL_D)
    for i, wdt in enumerate((120, 150, 96, 138)):
        c.stroke([(782, 122 + i * 32), (782 + wdt, 122 + i * 32)],
                 7, rgb("#cfe8dd"))
    c.arc(905, 108, 20, 15, 0, 180, 6, rgb("#cfe8dd"))  # chalk cup
    c.stroke([(885, 108), (925, 108)], 6, rgb("#cfe8dd"))
    c.polygon(heart_points(905, 205, 26, -14), rgb("#f6c9bd"))
    c.rect(700, 330, 280, 14, WOOD_D)                   # shelf
    for i, col in enumerate((CORAL, TEAL_L, AMBER)):
        x = 724 + i * 84
        c.rect(x, 292, 44, 38, col)
        c.arc(x + 50, 311, 13, 12, -80, 80, 7, col)
    # pendant lamps
    for x in (520, 700):
        c.stroke([(x, 0), (x, 74)], 6, INK)
        c.polygon([(x - 44, 118), (x + 44, 118), (x + 18, 72),
                   (x - 18, 72)], TEAL)
        c.ellipse(x, 124, 17, 12, SUN)

    # (the countertop itself is drawn later, in front of the owl's body)

    # ---- the owl ----------------------------------------------------------
    # soft shadow on the counter
    c.ellipse(392, 762, 238, 30, rgb("#d99a5f"))
    # ruffled ear tufts (behind head)
    for sgn in (-1, 1):
        bx = 392 + sgn * 148
        c.polygon([(bx, 306), (bx + sgn * 52, 196), (bx + sgn * 20, 262),
                   (bx + sgn * 72, 226), (bx + sgn * 34, 306),
                   (bx + sgn * 60, 292), (bx + sgn * 14, 350)], OWL_D)
    # body
    c.ellipse(392, 540, 232, 292, OWL)
    c.ellipse(392, 540, 232, 292, OWL)                  # (keeps edge solid)
    # scalloped chest feathers peeking above the apron
    for row, yy in enumerate((548, 584)):
        for i in range(5):
            c.arc(292 + i * 50 + (25 if row else 0), yy, 26, 20,
                  15, 165, 7, OWL_L)
    # face disc
    c.ellipse(392, 408, 182, 164, FACE)
    c.ellipse(392, 392, 150, 128, BELLY)
    # stray ruffled feathers on the crown
    c.stroke(c.bezier((356, 256), (348, 216), (324, 204), (306, 216)),
             12, OWL_D)
    c.stroke(c.bezier((402, 250), (410, 208), (434, 196), (454, 210)),
             12, OWL_D)
    c.stroke(c.bezier((380, 252), (380, 218), (366, 200), (350, 198)),
             10, OWL)

    # eyes: left half-shut, right wide and fixed on the mug
    for ex in (316, 468):
        c.ellipse(ex, 408, 56, 60, WHITE)
        c.ellipse(ex, 412, 44, 48, AMBER)
    # pupils look down-right, toward the pour
    c.ellipse(332, 430, 21, 24, INK)
    c.ellipse(486, 430, 21, 24, INK)
    c.ellipse(340, 420, 7, 8, WHITE)
    c.ellipse(494, 420, 7, 8, WHITE)
    # the famous half-shut lid (viewer-left eye): a heavy eyelid, not a patch
    lid = [(260, 396)] + c.bezier((262, 348), (300, 334), (340, 342),
                                  (372, 382), n=24)[1:]
    lid += c.bezier((372, 382), (338, 424), (294, 426), (260, 396), n=24)[1:]
    c.polygon(lid, rgb("#c99a63"))
    c.stroke(c.bezier((264, 398), (300, 428), (340, 424), (370, 386)),
             8, OWL_D)                                  # droopy lash line
    for i in range(3):                                  # sleepy lashes
        x = 286 + i * 32
        c.stroke([(x, 420 - i * 5), (x - 7, 436 - i * 5)], 6, OWL_D)
    # brows: one resigned, one concentrating
    c.stroke(c.bezier((272, 330), (312, 314), (348, 318), (368, 336)),
             11, OWL_D)
    c.stroke(c.bezier((424, 322), (462, 306), (500, 312), (518, 334)),
             11, OWL_D)
    # cheeks, beak (tiny open 'o' of concentration), chin fluff
    c.ellipse(272, 478, 34, 20, PINK)
    c.ellipse(512, 478, 34, 20, PINK)
    c.ellipse(392, 482, 17, 21, BEAK)
    c.ellipse(392, 486, 9, 12, rgb("#b85c14"))
    for i in range(3):
        c.arc(352 + i * 40, 528, 22, 16, 20, 160, 6, rgb("#e8cf9f"))
    # a bead of effort
    c.polygon([(548, 352), (566, 392), (548, 410), (530, 392)],
              rgb("#9fd4e8"))
    c.ellipse(548, 394, 17, 15, rgb("#9fd4e8"))
    c.ellipse(542, 388, 5, 7, WHITE)
    # floating Zzz
    for (zx, zy, s, col) in ((168, 104, 34, TEAL), (116, 62, 24, TEAL_L),
                             (230, 150, 20, TEAL_L)):
        c.stroke([(zx, zy), (zx + s, zy), (zx, zy + s), (zx + s, zy + s)],
                 9, col)

    # ---- apron: bib, shoulder straps, waistband, flared skirt -------------
    c.stroke(c.bezier((306, 566), (300, 606), (302, 636), (312, 660)),
             17, TEAL_D)                                # shoulder straps
    c.stroke(c.bezier((478, 566), (484, 606), (482, 636), (472, 660)),
             17, TEAL_D)
    bib = (c.bezier((300, 640), (340, 618), (444, 618), (484, 640))
           + c.bezier((484, 640), (496, 700), (512, 744), (528, 790))[1:]
           + [(256, 790)]
           + c.bezier((272, 744), (288, 700), (300, 640), (300, 640))[1:])
    c.polygon(bib, TEAL)
    c.polygon([(286, 692), (498, 692), (506, 722), (278, 722)], TEAL_D)
    c.stroke(c.bezier((300, 642), (342, 622), (442, 622), (484, 642)),
             9, TEAL_L)                                 # bib top stitching
    # pocket with a spoon and a proud little heart (above the counter edge)
    c.polygon([(344, 706), (440, 706), (436, 746), (348, 746)], TEAL_D)
    c.stroke([(382, 706), (382, 738)], 8, STEEL_L)
    c.ellipse(382, 698, 12, 15, STEEL_L)
    c.polygon(heart_points(414, 726, 14, 10), PINK)

    # ---- left wing resting on the counter, holding a cloth ----------------
    c.polygon(c.bezier((196, 600), (128, 660), (122, 724), (176, 756))
              + c.bezier((176, 756), (224, 748), (240, 700), (238, 640))[1:]
              + c.bezier((238, 640), (232, 600), (214, 588), (196, 600))[1:],
              OWL)
    for i in range(3):
        c.arc(168 + i * 6, 676 + i * 26, 30, 18, 100, 250, 6, OWL_L)
    # ---- countertop (in front of the body, under everything served) -------
    c.rect(0, 748, 1024, 276, WOOD_L)
    c.rect(0, 748, 1024, 18, WOOD_D)                    # back edge
    c.rect(0, 766, 1024, 6, rgb("#e0aa6b"))
    for yy in (838, 922):
        c.rect(0, yy, 1024, 5, WOOD)
    for (gx, gy, gl) in ((60, 806, 180), (330, 880, 220), (90, 966, 260),
                         (820, 806, 150), (430, 972, 180)):
        c.stroke([(gx, gy), (gx + gl, gy)], 5, rgb("#c98548"))
    c.ellipse(392, 776, 230, 22, rgb("#c98548"))        # owl's shadow
    # cloth under the resting wing-tip
    c.polygon([(142, 756), (244, 744), (262, 784), (158, 796)], CREAM)
    c.stroke([(152, 770), (252, 760)], 6, PINK)
    c.ellipse(196, 752, 34, 16, OWL)                    # wing-tip on cloth
    for i in range(3):
        c.arc(176 + i * 18, 748, 12, 9, 20, 160, 5, OWL_L)

    # ---- right wing reaching out with the milk pitcher --------------------
    # a clear arm-wing reaching out from the body to the pitcher handle,
    # drawn darker than the body so it reads against it
    c.stroke(c.bezier((548, 676), (606, 626), (632, 562), (630, 500)),
             66, OWL_D)
    for i in range(3):
        c.arc(584 + i * 18, 632 - i * 40, 24, 15, 200, 330, 6, OWL_L)

    # pitcher, tilted mid-pour (spout toward the mug)
    c.arc(636, 478, 44, 52, 110, 300, 17, STEEL_D)      # handle
    body = [(614, 430), (742, 478), (726, 596), (648, 622), (596, 540)]
    c.polygon(body, STEEL)
    c.polygon([(614, 430), (742, 478), (736, 522), (620, 486)], STEEL_L)
    c.polygon([(648, 622), (726, 596), (720, 560), (640, 584)], STEEL_D)
    c.ellipse(678, 454, 66, 21, WHITE, rot=20)          # milk surface
    c.ellipse(678, 454, 52, 15, FOAM, rot=20)
    c.polygon([(736, 470), (786, 500), (742, 512)], STEEL_D)   # spout lip
    c.stroke(c.bezier((640, 500), (652, 548), (656, 580), (664, 606)),
             13, STEEL_L)                               # highlight
    # wing-tip feathers gripping the handle
    for i in range(3):
        c.ellipse(612 + i * 8, 452 + i * 26, 17, 12, OWL, rot=30)

    # ---- the mug (big, foreground, centre of the joke) --------------------
    c.ellipse(712, 948, 196, 30, rgb("#d99a5f"))        # shadow
    c.ellipse(712, 932, 188, 34, CREAM)                 # saucer
    c.ellipse(712, 926, 150, 26, rgb("#f3ddba"))
    c.arc(872, 838, 62, 74, -78, 78, 34, CORAL_D)       # handle
    c.arc(872, 838, 62, 74, -78, 78, 22, CORAL)
    mug = (c.bezier((566, 742), (562, 852), (592, 922), (652, 934))
           + [(772, 934)]
           + c.bezier((832, 922), (860, 852), (858, 742), (858, 742))[1:])
    c.polygon(mug, CORAL)
    c.polygon([(566, 742), (858, 742), (856, 796), (568, 796)], CORAL_D)
    c.stroke(c.bezier((606, 786), (600, 852), (614, 900), (640, 922)),
             16, rgb("#f08a72"))                        # glaze highlight
    # coffee surface
    c.ellipse(712, 742, 146, 48, COFFEE)
    c.ellipse(712, 740, 130, 40, COFFEE_L)
    # THE crooked heart: fat left lobe, shy right lobe, leaning hard.
    # Cheated a little upright (not fully flattened) so the gag reads
    # at a glance, with one foam blob trailing off its shy side.
    c.polygon(heart_points(692, 736, 80, -13, squash_right=0.44,
                           yscale=0.72), FOAM)
    c.ellipse(786, 724, 17, 8, FOAM)
    c.ellipse(812, 714, 9, 5, FOAM)
    # a foam dribble escaping over the rim
    c.stroke(c.bezier((596, 752), (584, 792), (588, 824), (600, 846)),
             15, FOAM)
    c.ellipse(602, 852, 11, 13, FOAM)
    # proud sparkle by the heart
    for (sx, sy, s) in ((820, 668, 20), (606, 650, 14)):
        c.stroke([(sx, sy - s), (sx, sy + s)], 7, SUN)
        c.stroke([(sx - s, sy), (sx + s, sy)], 7, SUN)

    # ---- milk stream (drawn over pitcher lip and coffee) ------------------
    stream = c.bezier((778, 502), (756, 584), (730, 660), (714, 730), n=36)
    for i in range(len(stream) - 1):
        wdt = 17 - 9 * i / len(stream)
        c.stroke([stream[i], stream[i + 1]], wdt, WHITE)
    c.ellipse(716, 734, 15, 7, WHITE)                   # splash crown
    for (dx, dy, r) in ((742, 710, 6), (762, 734, 5), (668, 706, 5)):
        c.ellipse(dx, dy, r, r, WHITE)
    # stray droplets, because first attempts
    c.ellipse(806, 620, 7, 10, WHITE)
    c.ellipse(842, 700, 6, 9, WHITE)
    c.ellipse(640, 880, 16, 7, FOAM)                    # spill on saucer

    # ---- steam curls --------------------------------------------------------
    for (sx, ph) in ((828, 2.2),):
        pts = [(sx + 30 * math.sin(ph + i / 4.2), 706 - i * 10)
               for i in range(15)]
        c.stroke(pts, 10, rgb("#fdeed3"))

    # ---- croissant + beans on the counter ---------------------------------
    c.ellipse(150, 902, 104, 24, CREAM)
    c.ellipse(150, 896, 82, 18, rgb("#f3ddba"))
    for (cx, cy, rx, ry, rot) in ((104, 874, 34, 22, -24), (140, 860, 40, 26, -6),
                                  (180, 862, 38, 24, 12), (208, 880, 30, 20, 30)):
        c.ellipse(cx, cy, rx, ry, rgb("#d98e3f"), rot=rot)
        c.ellipse(cx - 6, cy - 7, rx * 0.55, ry * 0.5, rgb("#eda854"),
                  rot=rot)
    for (bx, by, rot) in ((470, 872, 24), (512, 902, -18), (452, 918, 60),
                          (920, 886, 12), (952, 922, -34)):
        c.ellipse(bx, by, 17, 12, COFFEE, rot=rot)
        c.stroke([(bx - 12 * math.cos(math.radians(rot)),
                   by - 12 * math.sin(math.radians(rot))),
                  (bx + 12 * math.cos(math.radians(rot)),
                   by + 12 * math.sin(math.radians(rot)))], 4, COFFEE_L)
    # little "first day" name-badge star on the apron strap
    c.ellipse(458, 664, 17, 17, SUN)
    c.polygon(heart_points(458, 666, 11, 0, squash_right=1.0), CORAL)


def downsample(c):
    """Box-downsample the supersampled canvas to W x H RGB bytes."""
    src = c.px
    out = bytearray(W * H * 3)
    stride = CW * 3
    for y in range(H):
        r0 = (2 * y) * stride
        r1 = r0 + stride
        o = y * W * 3
        for x in range(W):
            i = x * 6
            j = o + x * 3
            out[j] = (src[r0 + i] + src[r0 + i + 3]
                      + src[r1 + i] + src[r1 + i + 3]) >> 2
            out[j + 1] = (src[r0 + i + 1] + src[r0 + i + 4]
                          + src[r1 + i + 1] + src[r1 + i + 4]) >> 2
            out[j + 2] = (src[r0 + i + 2] + src[r0 + i + 5]
                          + src[r1 + i + 2] + src[r1 + i + 5]) >> 2
    return bytes(out)


def png_bytes(rgb_data):
    raw = bytearray()
    row = W * 3
    for y in range(H):
        raw.append(0)
        raw += rgb_data[y * row:(y + 1) * row]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    canvas = Canvas()
    draw(canvas)
    data = png_bytes(downsample(canvas))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(data)
    os.chmod(path, 0o644)
    print(f"wrote {path} ({len(data)} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
