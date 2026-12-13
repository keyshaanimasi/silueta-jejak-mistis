"""Kontrakan Setengah Harga v2 — siluet horizontal Jejak Mistis, tanpa teks/caption.

Animasi diasah ke arah referensi Kepo Nalar (tekniknya saja): Rian beridentitas
topi pet + ransel, pose duduk/jongkok/close-up, bayangan dinding berlengan
panjang, hantu rambut panjang mata merah, palet interior hangat vs eksterior
dingin, kamera pan + parallax, gerakan sekunder di semua shot.
Timing segmen sama dengan v1 (mengikuti narasi Puck).
"""
import math

import numpy as np

from silueta_studio import (R, addglow, bayangan_dinding, brasas, cena, daun_jatuh,
                            disco, ease, fin, hantu, haze, pessoa, pessoa_duduk,
                            pessoa_jongkok, sky, softblob, wajah_closeup)

INK = (6, 5, 8)
RIM_WARM = (255, 178, 98)
RIM_COLD = (168, 204, 238)
TEAL = (120, 225, 210)


def clamp(u, a=0.0, b=1.0):
    return min(b, max(a, u))


def kedip_lampu(t, dips=()):
    v = 0.88 + 0.12 * math.sin(t * 23.0) * math.sin(t * 7.3 + 1.0)
    for t0 in dips:
        dt = t - t0
        if 0 <= dt < 0.55:
            v *= 1 - 0.72 * math.exp(-dt * 9.0) * (0.6 + 0.4 * math.sin(dt * 70.0))
    return clamp(v, 0.12, 1.05)


def bintang(f, t, n=90, seed=4):
    rr = np.random.default_rng(seed)
    for _ in range(n):
        x, y, ph = rr.uniform(0, 1920), rr.uniform(24, 520), rr.uniform(0, 6.3)
        addglow(f, x, y, rr.uniform(1.0, 2.2), (205, 228, 235), 0.7 + 0.45 * math.sin(t * 2.1 + ph))


def deretan(f, tl, par, spacing, base_y, s, col, seed, speed=210.0, lit_units=None):
    """Deretan unit kontrakan parallax: tinggi bervariasi, atap menjorok, teras
    bertiang, jendela hangat berkedip — tidak kotak seragam."""
    total = tl * speed * par
    k0 = int(total // spacing); off = total % spacing
    for i in range(-1, int(1920 // spacing) + 3):
        unit = i + k0
        x = i * spacing - off + spacing * 0.5
        rr = np.random.default_rng(seed * 1000 + unit)
        w = spacing * rr.uniform(0.72, 0.84); h = 275 * s * rr.uniform(0.82, 1.14)
        roof_h = rr.uniform(64, 108) * s
        r = R(f, x - w / 2 - 60, base_y - h - roof_h - 40, x + w / 2 + 60, base_y + 16)
        if not r.ok:
            continue
        r.poly([(x - w / 2, base_y), (x - w / 2, base_y - h), (x + w / 2, base_y - h),
                (x + w / 2, base_y)], col)
        # atap menjorok dengan lisplang
        r.poly([(x - w / 2 - 34 * s, base_y - h + 6 * s), (x - w * 0.08, base_y - h - roof_h),
                (x + w / 2 + 34 * s, base_y - h + 6 * s)], col)
        r.line([(x - w / 2 - 34 * s, base_y - h + 6 * s), (x + w / 2 + 34 * s, base_y - h + 6 * s)],
               tuple(min(255, c + 26) for c in col), 3 * s, a=0.5)
        # teras: atap kecil + tiang di depan pintu
        px = x + w * 0.20
        r.poly([(px - 8 * s, base_y - h * 0.60), (px + w * 0.30, base_y - h * 0.60),
                (px + w * 0.34, base_y - h * 0.66), (px - 12 * s, base_y - h * 0.66)], col)
        r.line([(px + w * 0.28, base_y - h * 0.60), (px + w * 0.28, base_y)], col, 7 * s)
        r.poly([(px, base_y), (px, base_y - h * 0.52), (px + w * 0.20, base_y - h * 0.52),
                (px + w * 0.20, base_y)], tuple(max(0, c - 6) for c in col))      # pintu
        lit = (lit_units is None and rr.random() < 0.5) or (lit_units and unit in lit_units)
        wx, wy = x - w * 0.24, base_y - h * 0.62
        if lit:
            fl = 0.72 + 0.28 * math.sin(tl * 19 + unit * 2.7) * math.sin(tl * 6.1 + unit)
            addglow(f, wx, wy, 58 * s, (255, 186, 104), 0.5 * fl)
            r.poly([(wx - 22 * s, wy - 30 * s), (wx + 22 * s, wy - 30 * s),
                    (wx + 22 * s, wy + 30 * s), (wx - 22 * s, wy + 30 * s)],
                   (255, 204, 132), a=min(1.0, fl))
            r.line([(wx, wy - 30 * s), (wx, wy + 30 * s)], col, 4 * s)
            r.line([(wx - 22 * s, wy), (wx + 22 * s, wy)], col, 4 * s)
        else:
            r.poly([(wx - 22 * s, wy - 30 * s), (wx + 22 * s, wy - 30 * s),
                    (wx + 22 * s, wy + 30 * s), (wx - 22 * s, wy + 30 * s)],
                   tuple(min(255, c + 18) for c in col), a=0.8)
        if rr.random() < 0.55:                                                      # pohon sela unit
            tx = x + w / 2 + spacing * 0.07
            r.line([(tx, base_y), (tx + 6 * s, base_y - 175 * s)], col, 12 * s)
            for j in range(5):
                a = rr.uniform(-2.6, -0.5); L = rr.uniform(64, 128) * s
                bx, by = tx + 6 * s, base_y - rr.uniform(112, 172) * s
                r.line([(bx, by), (bx + L * math.cos(a), by + L * math.sin(a))], col, 5 * s)


def tanah_gang(f, tl, speed=210.0, base_y=892):
    R(f, 0, base_y - 32, 1920, 1080).poly([(-60, base_y), (1980, base_y), (1980, 1140), (-60, 1140)], (5, 10, 12))
    R(f, 0, base_y - 32, 1920, 1080).poly([(-60, base_y + 12), (1980, base_y + 12),
                                           (1980, base_y + 80), (-60, base_y + 80)], (13, 24, 26), a=0.85)
    off = (tl * speed) % 190
    for i in range(-1, 12):
        x = i * 190 - off + 60
        r = R(f, x - 60, base_y + 26, x + 60, base_y + 76)
        if r.ok:
            r.ell(x, base_y + 48 + (i % 3) * 9, 34, 6, (30, 48, 52), a=0.5)


def rumput_depan(f, tl, speed=360.0):
    rr = np.random.default_rng(31)
    for i in range(44):
        bx = rr.uniform(0, 2140); hh = rr.uniform(55, 150); ln = rr.uniform(-0.3, 0.3)
        x = (bx - tl * speed) % 2140 - 110
        r = R(f, x - 70, 1080 - hh - 10, x + 70, 1090)
        if r.ok:
            r.line([(x, 1085), (x + ln * hh * 0.5 - 14, 1085 - hh * 0.6),
                    (x + ln * hh - 30, 1085 - hh)], (3, 6, 7), rr.uniform(5, 9))


def langit_malam(f, tl, moon=(1580, 200, 105)):
    sky(f, "luar_v2", [(0, (4, 11, 17)), (0.5, (10, 27, 35)), (0.78, (17, 40, 45)), (1, (5, 11, 13))])
    bintang(f, tl)
    disco(f, moon[0], moon[1], moon[2], col=(226, 238, 240), k=0.95)


# ------------------------------------------------------------- interior hangat
def interior(f, tl, flick=1.0, lampu=(700, 292), jendela=True):
    """Ruangan kontrakan hangat: dinding cokelat-oranye, jendela dingin di kiri,
    lantai, lampu gantung berayun + berkedip, kerucut cahaya menari, debu."""
    sky(f, "dalam_v2", [(0, (34, 20, 13)), (0.52, (82, 48, 26)), (0.8, (56, 32, 19)), (1, (22, 13, 9))])
    if jendela:
        wx, wy = 300, 430
        r = R(f, wx - 170, wy - 260, wx + 170, wy + 260)
        if r.ok:
            r.poly([(wx - 118, wy - 205), (wx + 118, wy - 205), (wx + 118, wy + 205),
                    (wx - 118, wy + 205)], (16, 34, 44), a=0.92)
            addglow(f, wx, wy - 60, 150, (120, 170, 205), 0.35)
            r.line([(wx, wy - 205), (wx, wy + 205)], INK, 9)
            r.line([(wx - 118, wy), (wx + 118, wy)], INK, 9)
            sway = math.sin(tl * 0.9) * 6                                   # tirai bergoyang
            r.poly([(wx - 118, wy - 205), (wx - 58 + sway, wy - 205),
                    (wx - 74 + sway, wy + 205), (wx - 118, wy + 205)], (10, 8, 10))
    R(f, 0, 800, 1920, 1080).poly([(-60, 868), (1980, 868), (1980, 1140), (-60, 1140)], (26, 15, 10))
    R(f, 0, 800, 1920, 1080).line([(-60, 868), (1980, 868)], (120, 72, 38), 3, a=0.5)
    for x in range(-200, 2100, 300):                                        # papan lantai
        R(f, 0, 860, 1920, 1080).line([(x, 1080), (x + 180, 868)], (16, 9, 6), 4, a=0.6)
    if lampu:
        sway = math.sin(tl * 1.15) * 16
        lx, ly = lampu[0] + sway, lampu[1]
        r = R(f, lx - 340, -10, lx + 340, 980)
        if r.ok:
            r.line([(lampu[0], -30), (lx, ly - 34)], INK, 5)
            r.poly([(lx - 74, ly - 6), (lx + 74, ly - 6), (lx + 30, ly - 58), (lx - 30, ly - 58)], INK)
            r.poly([(lx - 66, ly), (lx + 66, ly), (lx + 330, 905), (lx - 330, 905)],
                   (255, 182, 102), a=0.085 * flick)
        addglow(f, lx, ly + 16, 210, (255, 186, 104), 1.15 * flick)
        addglow(f, lx, ly + 14, 46, (255, 226, 170), 2.2 * flick)


def pintu_km(f, x=1400, y=905, w=290, h=565, buka=0.0, cahaya=0.0, tl=0.0, shower_on=0.0):
    """Pintu kamar mandi: celah cahaya dingin saat terbuka, siluet shower +
    air mengalir terlihat di celah, kabut uap keluar."""
    r = R(f, x - 80, y - h - 80, x + w + 190, y + 30)
    if not r.ok:
        return
    r.poly([(x - 26, y), (x - 26, y - h - 26), (x + w + 26, y - h - 26), (x + w + 26, y)], (44, 28, 18))
    r.poly([(x, y), (x, y - h), (x + w, y - h), (x + w, y)], (4, 7, 10))
    if cahaya > 0.01:
        fl = cahaya * kedip_lampu(tl * 1.7)
        addglow(f, x + w / 2, y - h / 2, 250, (170, 215, 240), 0.34 * fl)
        r.poly([(x, y), (x, y - h), (x + w, y - h), (x + w, y)], (140, 185, 220), a=0.20 * fl)
    gap = w * clamp(buka)
    if gap > 4:
        addglow(f, x + gap / 2, y - h / 2, 220, (185, 225, 255), 0.5 * clamp(buka * 2))
        r.poly([(x, y), (x, y - h), (x + gap, y - h), (x + gap, y)], (168, 208, 238), a=0.62)
        # siluet shower di dalam celah cahaya
        sx = x + gap * 0.62
        r.line([(sx, y - 60), (sx, y - h + 70), (sx + 52, y - h + 70)], (20, 34, 48), 11)
        r.poly([(sx + 30, y - h + 74), (sx + 78, y - h + 74), (sx + 64, y - h + 104),
                (sx + 42, y - h + 104)], (20, 34, 48))
        if shower_on > 0.01:
            for i in range(20):
                xx = sx + 40 + (i % 7) * 6 + math.sin(tl * 17 + i) * 2.5
                yy = y - h + 112 + ((i * 61 + tl * 640) % (h - 190))
                r.line([(xx, yy), (xx - 4, yy + 38)], (215, 240, 255), 3, a=0.6 * shower_on)
            softblob(f, sx + 52, y - 70, 120, (190, 220, 240), 0.22 * shower_on)
        # daun pintu membuka miring ke kanan
        r.poly([(x + gap, y), (x + gap, y - h), (x + w + 88, y - h + 52), (x + w + 88, y)], (12, 8, 7))
        r.ell(x + gap + 26, y - h * 0.48, 9, 9, (200, 170, 120), a=0.9)
    else:
        r.line([(x + 24, y - 24), (x + 24, y - h + 24), (x + w - 24, y - h + 24),
                (x + w - 24, y - 24), (x + 24, y - 24)], (70, 46, 30), 6)
        r.ell(x + w - 48, y - h * 0.48, 10, 10, (200, 170, 120), a=0.85)
    if shower_on > 0.01:                                                    # uap merembes keluar
        haze(f, y - 120, 80, (165, 200, 230), 0.16 * shower_on)


def tempat_tidur(f, x=170, y=925, s=1.0):
    r = R(f, x - 60, y - 300 * s, x + 760 * s, y + 40)
    if not r.ok:
        return
    r.poly([(x, y - 55 * s), (x, y - 285 * s), (x + 70 * s, y - 285 * s), (x + 70 * s, y - 55 * s)], INK)
    r.poly([(x, y - 55 * s), (x + 690 * s, y - 55 * s), (x + 690 * s, y), (x, y)], INK)
    r.poly([(x + 35 * s, y - 105 * s), (x + 675 * s, y - 105 * s), (x + 690 * s, y - 55 * s),
            (x, y - 55 * s)], (52, 34, 22))
    r.poly([(x + 80 * s, y - 145 * s), (x + 285 * s, y - 145 * s), (x + 300 * s, y - 105 * s),
            (x + 65 * s, y - 105 * s)], (96, 66, 42))
    r.poly([(x + 330 * s, y - 118 * s), (x + 650 * s, y - 118 * s), (x + 675 * s, y - 55 * s),
            (x + 330 * s, y - 55 * s)], (34, 22, 16))


def ransel_terbuka(f, x, y, s=1.0, buka=1.0):
    r = R(f, x - 170 * s, y - 240 * s, x + 170 * s, y + 30)
    if not r.ok:
        return
    r.poly([(x - 92 * s, y), (x - 78 * s, y - 132 * s), (x + 78 * s, y - 132 * s), (x + 92 * s, y)], INK)
    r.ell(x, y - 132 * s, 78 * s, 20 * s, (30, 20, 14))
    if buka > 0.05:                                                         # tutup ransel terbuka
        r.poly([(x - 78 * s, y - 132 * s), (x - 158 * s * buka, y - (132 + 84 * buka) * s),
                (x - 6 * s, y - 152 * s)], (22, 15, 11))
    r.line([(x - 78 * s, y - 66 * s), (x + 78 * s, y - 66 * s)], (120, 80, 46), 5 * s, a=0.7)
    r.line([(x - 40 * s, y - 130 * s), (x - 40 * s, y - 8 * s)], (90, 60, 36), 4 * s, a=0.6)
    r.line([(x + 40 * s, y - 130 * s), (x + 40 * s, y - 8 * s)], (90, 60, 36), 4 * s, a=0.6)


# ------------------------------------------------------------------- S01 hook
@cena("S01", cap=None, prova=0.55, escala="hook kontrakan malam")
def s01(f, tl, d, c):
    langit_malam(f, tl, moon=(1560, 195, 112))
    deretan(f, tl, par=0.16, spacing=540, base_y=800, s=0.8, col=(15, 28, 32), seed=11, speed=60)
    haze(f, 775, 70, (120, 165, 175), 0.20 + 0.06 * math.sin(tl * 0.9))
    deretan(f, tl, par=0.34, spacing=680, base_y=892, s=1.15, col=(7, 15, 19), seed=23, speed=60)
    tanah_gang(f, tl, speed=20)
    # satu jendela menyala berkedip lalu padam di akhir hook
    fl = kedip_lampu(tl, dips=(5.6, 6.4)) * (1 - ease((tl - 6.9) / 0.7))
    if fl > 0.02:
        addglow(f, 760, 560, 130, (255, 186, 104), 0.55 * fl)
        r = R(f, 700, 480, 820, 640)
        if r.ok:
            r.poly([(724, 512), (796, 512), (796, 608), (724, 608)], (255, 204, 132), a=min(1.0, fl))
            r.line([(760, 512), (760, 608)], (7, 15, 19), 6)
    # hantu diam jauh di ujung gang, mata merah samar berdenyut
    alpha = 0.62 * ease((tl - 2.2) / 2.4)
    if alpha > 0.01:
        hantu(f, 1645, 898, 1.18, alpha=alpha, rimcol=RIM_COLD, rimk=0.7,
              mata=clamp(0.55 + 0.35 * math.sin(tl * 2.6), 0.25, 0.95), goyang=tl * 1.1)
    haze(f, 880, 55, (125, 170, 180), 0.26 + 0.07 * math.sin(tl * 1.2 + 2.0))
    daun_jatuh(f, tl, n=20, seed=5, col=(26, 44, 34), angin=-150)
    brasas(f, tl, n=12, seed=9, col=(150, 240, 172), k=0.42, y0=420, y1=960, vx=-40)
    rumput_depan(f, tl, speed=55)
    fin(f, bloom=0.42, sat=1.1)


# ------------------------------------------------------- S02 pulang shift malam
@cena("S02", cap=None, prova=0.55, escala="Rian pulang, pan+parallax")
def s02(f, tl, d, c):
    langit_malam(f, tl, moon=(330, 185, 88))
    speed = 205.0                                                           # selaras langkah kaki
    deretan(f, tl, par=0.30, spacing=540, base_y=800, s=0.82, col=(15, 28, 32), seed=11, speed=speed)
    haze(f, 775, 70, (120, 165, 175), 0.18 + 0.05 * math.sin(tl * 0.9))
    deretan(f, tl, par=0.62, spacing=680, base_y=892, s=1.18, col=(7, 15, 19), seed=23, speed=speed)
    tanah_gang(f, tl, speed=speed)
    # tiang lampu jalan lewat berkala, cahaya hangat menyapu Rian
    for k in range(3):
        lx = 2100 - ((tl * speed * 0.92 + k * 980) % 2940)
        if -80 < lx < 2000:
            r = R(f, lx - 30, 250, lx + 130, 910)
            if r.ok:
                r.line([(lx, 900), (lx, 330), (lx + 86, 330)], INK, 12)
                fl = kedip_lampu(tl + k * 3.1)
                addglow(f, lx + 92, 356, 150, (255, 190, 110), 0.55 * fl)
                r.ell(lx + 92, 356, 22, 28, (255, 218, 150), a=0.95)
    haze(f, 880, 55, (125, 170, 180), 0.22 + 0.06 * math.sin(tl * 1.2 + 2.0))
    # Rian berjalan pulang, kamera pan mengikutinya
    pessoa(f, 960 + math.sin(tl * 2.1) * 6, 928, 1.6, walk=tl * 4.2, marcha=1.0,
           facing=1, topi=True, ransel=True, rimcol=RIM_COLD, rimk=0.95)
    daun_jatuh(f, tl, n=20, seed=6, col=(26, 44, 34), angin=-230)
    brasas(f, tl, n=14, seed=9, col=(150, 240, 172), k=0.5, y0=420, y1=960, vx=-60)
    rumput_depan(f, tl, speed=speed * 1.7)
    fin(f, bloom=0.42, sat=1.1)


# --------------------------------------------- S03 lampu kamar mandi menyala sendiri
@cena("S03", cap=None, prova=0.62, escala="interior hangat, lampu menyala sendiri")
def s03(f, tl, d, c):
    flick = kedip_lampu(tl, dips=(3.55,))
    interior(f, tl, flick=flick, lampu=(640, 292))
    tempat_tidur(f, 150, 928, 0.95)
    # cahaya kamar mandi: mati -> berkedip -> menyala sendiri ("hari kedua")
    if tl < 3.1:
        cahaya = 0.0
    elif tl < 4.0:
        cahaya = 0.25 + 0.75 * abs(math.sin(tl * 14))
    else:
        cahaya = 1.0
    pintu_km(f, 1400, 905, buka=0.0, cahaya=cahaya, tl=tl)
    if cahaya > 0.02:                                                       # cahaya merembes bawah pintu
        addglow(f, 1545, 900, 170, (185, 225, 255), 0.4 * cahaya)
    # Rian duduk memeluk lutut di tikar, menoleh saat lampu menyala
    rx, ry = 980, 918
    r = R(f, rx - 280, ry - 50, rx + 280, ry + 50)
    if r.ok:
        r.ell(rx, ry + 8, 250, 27, (44, 26, 16), a=0.9)
        r.ell(rx, ry + 8, 250, 27, (150, 92, 48), a=0.16)
    toleh = ease((tl - 3.7) / 1.1)
    napas = min(tl, 4.6) * 1.9                                             # napas tertahan setelahnya
    pessoa_duduk(f, rx, ry, 1.72, facing=1, rimcol=RIM_WARM, rimk=1.05,
                 napas=napas, toleh=toleh)
    brasas(f, tl, n=16, seed=3, col=(255, 196, 128), k=0.45, y0=180, y1=920, vx=15)
    fin(f, bloom=0.42, sat=1.13)


# ------------------------------------------------- S04 shower + bayangan dinding
@cena("S04", cap=None, prova=0.62, escala="shower mengalir, bayangan dinding")
def s04(f, tl, d, c):
    flick = kedip_lampu(tl, dips=(4.2, 9.8))
    interior(f, tl, flick=flick, lampu=(560, 292))
    tempat_tidur(f, 120, 928, 0.92)
    on = ease((tl - 2.4) / 1.6)                                             # shower mulai mengalir
    pintu_km(f, 1420, 905, buka=0.10 + 0.04 * math.sin(tl * 1.2), cahaya=0.55 * on,
             tl=tl, shower_on=on)
    # bayangan hantu berlengan panjang membesar di dinding tengah
    u = ease((tl - 5.2) / 5.5)
    if u > 0.01:
        bayangan_dinding(f, 1180, 872, s=0.72 + 0.55 * u,
                         alpha=0.58 * u * (0.82 + 0.18 * flick),
                         julur=0.9 * ease((tl - 7.0) / 4.5))
    # Rian duduk membeku menghadap pintu, napas berhenti di akhir
    rx, ry = 820, 918
    r = R(f, rx - 280, ry - 50, rx + 280, ry + 50)
    if r.ok:
        r.ell(rx, ry + 8, 250, 27, (44, 26, 16), a=0.9)
    napas = min(tl, 10.8) * 1.9
    pessoa_duduk(f, rx, ry, 1.72, facing=1, rimcol=RIM_WARM, rimk=1.0,
                 napas=napas, toleh=0.35 * ease((tl - 3.0) / 2.0))
    brasas(f, tl, n=14, seed=4, col=(255, 196, 128), k=0.4, y0=180, y1=920, vx=13)
    fin(f, bloom=0.44, sat=1.12)


# ------------------------------------------- S05 jejak kaki bercahaya + close-up
@cena("S05", cap=None, prova=0.6, escala="jejak kaki menyala berurutan, close-up kaget")
def s05(f, tl, d, c):
    flick = kedip_lampu(tl, dips=(6.9,))
    interior(f, tl, flick=flick * 0.8, lampu=(560, 292))
    tempat_tidur(f, 130, 932, 1.0)
    pintu_km(f, 1420, 905, buka=0.08, cahaya=0.4, tl=tl, shower_on=0.25)
    # jejak kaki basah bercahaya menyala berurutan: kamar mandi -> tempat tidur
    n = 8
    for i in range(n):
        u = i / (n - 1)
        x = 1380 - u * 640; y = 958 - u * 30 + ((i % 2) * 36 - 18)
        a = ease((tl - 1.2 - i * 0.72) / 1.0)
        if a <= 0.01:
            continue
        pulse = 0.82 + 0.18 * math.sin(tl * 3.2 - i * 0.9)
        addglow(f, x, y, 62, TEAL, 0.46 * a * pulse)
        r = R(f, x - 75, y - 60, x + 75, y + 60)
        if r.ok:
            r.ell(x, y, 36, 16, (150, 240, 225), a=0.7 * a * pulse)
            for j in range(4):
                r.ell(x - 32 + j * 18, y - 26 - ((j % 2) * 5), 7, 6, (170, 248, 232), a=0.72 * a)
    # Rian berdiri menunduk mengikuti jejak, lalu membeku
    pessoa(f, 1020, 940, 1.58, walk=0, marcha=0, facing=-1, topi=True, ransel=False,
           rimcol=TEAL, rimk=0.8)
    brasas(f, tl, n=12, seed=5, col=(255, 196, 128), k=0.36, y0=180, y1=920, vx=12)
    # close-up wajah kaget menimpa di akhir segmen ("menuju tempat tidurnya")
    u = ease((tl - 7.7) / 0.9)
    if u > 0.01:
        f *= (1 - 0.86 * u)
        addglow(f, 700, 420, 560, (255, 170, 92), 0.7 * flick * u)
        mata = 1.0 + 0.55 * ease((tl - 8.6) / 0.6)
        mulut = ease((tl - 9.1) / 0.6)
        recoil = ease((tl - 8.65) / 0.4)
        wajah_closeup(f, 905 - 30 * recoil, 525 + 12 * recoil, 1.14 + 0.1 * ease((tl - 7.7) / 3.4),
                      toleh=0.55 * ease((tl - 8.0) / 1.4), mata=mata, mulut=mulut,
                      rimcol=RIM_WARM, rimk=1.2, alpha=u)
        brasas(f, tl, n=10, seed=7, col=(255, 200, 140), k=0.36, y0=120, y1=980, vx=12)
    fin(f, bloom=0.45, sat=1.13)


# ------------------------------------------------------- S06 tetangga bicara
@cena("S06", cap=None, prova=0.55, escala="tetangga berpeci bicara, penghuni lama pergi")
def s06(f, tl, d, c):
    langit_malam(f, tl, moon=(960, 180, 96))
    deretan(f, tl, par=0.10, spacing=560, base_y=800, s=0.8, col=(15, 28, 32), seed=11, speed=26)
    haze(f, 775, 70, (120, 165, 175), 0.18 + 0.05 * math.sin(tl * 0.9))
    deretan(f, tl, par=0.20, spacing=700, base_y=892, s=1.15, col=(7, 15, 19), seed=23, speed=26)
    tanah_gang(f, tl, speed=8)
    # lampu teras hangat di atas kedua tokoh
    fl = kedip_lampu(tl, dips=(8.4,))
    addglow(f, 960, 470, 330, (255, 186, 104), 0.6 * fl)
    r = R(f, 880, 380, 1040, 560)
    if r.ok:
        r.line([(960, 392), (960, 452)], INK, 6)
        r.poly([(912, 486), (1008, 486), (980, 448), (940, 448)], INK)
        r.ell(960, 492, 26, 32, (255, 220, 155), a=min(1.0, fl))
    # penghuni lama pergi menjauh di latar, samar, membawa tas
    px = 240 + (tl * 62) % 620
    pessoa(f, px, 872, 0.92, walk=tl * 3.1, marcha=1.0, facing=1, alpha=0.5,
           rimcol=RIM_COLD, rimk=0.5)
    # tetangga berpeci bicara (anggukan kepala), Rian mendengarkan membeku
    angguk = math.sin(tl * 2.6) * 3.5 * (0.4 + 0.6 * abs(math.sin(tl * 0.55)))
    pessoa(f, 830, 935, 1.58, walk=0, marcha=0, facing=1, peci=True,
           bob=angguk, rimcol=RIM_WARM, rimk=0.95)
    pessoa(f, 1095, 935, 1.58, walk=0, marcha=0, facing=-1, topi=True, ransel=True,
           rimcol=RIM_WARM, rimk=0.9)
    haze(f, 880, 55, (125, 170, 180), 0.24 + 0.06 * math.sin(tl * 1.2 + 2.0))
    daun_jatuh(f, tl, n=18, seed=8, col=(26, 44, 34), angin=-140)
    brasas(f, tl, n=12, seed=9, col=(150, 240, 172), k=0.45, y0=420, y1=960, vx=-45)
    rumput_depan(f, tl, speed=40)
    fin(f, bloom=0.42, sat=1.1)


# ------------------------------------------------- S07 mengemasi tas, malam keenam
@cena("S07", cap=None, prova=0.62, escala="jongkok mengemasi ransel, bayangan samar")
def s07(f, tl, d, c):
    flick = kedip_lampu(tl, dips=(4.9,))
    interior(f, tl, flick=flick, lampu=(640, 292))
    tempat_tidur(f, 130, 928, 0.95)
    pintu_km(f, 1420, 905, buka=0.0, cahaya=0.14, tl=tl)
    # bayangan samar mulai muncul di dinding belakang, Rian tidak sadar
    u = ease((tl - 2.6) / 2.8)
    if u > 0.01:
        bayangan_dinding(f, 1230, 872, s=0.62 + 0.3 * u,
                         alpha=0.34 * u * (0.82 + 0.18 * flick),
                         julur=0.45 * ease((tl - 3.6) / 2.0))
    ransel_terbuka(f, 1085, 940, 1.35, buka=ease(tl / 1.2))
    pessoa_jongkok(f, 880, 938, 1.66, facing=1, rimcol=RIM_WARM, rimk=1.0,
                   gerak=(tl * 0.42) % 1.0)
    brasas(f, tl, n=14, seed=3, col=(255, 196, 128), k=0.42, y0=180, y1=920, vx=14)
    fin(f, bloom=0.42, sat=1.13)


# ---------------------------------------------- S08 pintu terbuka, shower lagi
@cena("S08", cap=None, prova=0.65, escala="pintu terbuka perlahan, cahaya dingin")
def s08(f, tl, d, c):
    flick = kedip_lampu(tl, dips=(1.15,)) * 0.55
    interior(f, tl, flick=flick, lampu=(560, 292))
    tempat_tidur(f, 110, 932, 0.92)
    ransel_terbuka(f, 760, 945, 1.15, buka=0.7)
    on = ease((tl - 0.8) / 1.5)
    pintu_km(f, 1300, 908, w=320, h=590, buka=0.04 + 0.30 * on, cahaya=0.75 * on,
             tl=tl, shower_on=on)
    # Rian membeku di tengah ruangan menghadap pintu
    pessoa(f, 960, 942, 1.6, walk=0, marcha=0, facing=1, topi=True, ransel=False,
           rimcol=(190, 220, 245), rimk=0.9)
    brasas(f, tl, n=10, seed=4, col=(200, 220, 240), k=0.32, y0=180, y1=920, vx=10)
    fin(f, bloom=0.45, sat=1.1)


# ------------------------------------------------- S09 bisikan terakhir
@cena("S09", cap=None, prova=0.68, escala="hantu fade-in di celah pintu, fade to black")
def s09(f, tl, d, c):
    flick = kedip_lampu(tl, dips=(0.7,)) * 0.4
    interior(f, tl, flick=flick, lampu=(560, 292))
    tempat_tidur(f, 90, 935, 0.9)
    on = 0.85
    pintu_km(f, 1240, 912, w=350, h=615, buka=0.16 + 0.22 * ease(tl / 2.6),
             cahaya=0.85, tl=tl, shower_on=on)
    # hantu fade-in di celah pintu, mata merah, momen ditahan
    alpha = 0.96 * ease((tl - 0.55) / 1.7)
    if alpha > 0.01:
        hantu(f, 1338, 905, 1.42, alpha=alpha, rimcol=(170, 215, 240), rimk=0.95,
              mata=clamp(0.9 + 0.45 * math.sin(tl * 3.4), 0.5, 1.35), goyang=tl * 1.2)
    # Rian membeku di latar depan kiri
    pessoa(f, 720, 948, 1.66, walk=0, marcha=0, facing=1, topi=True, ransel=False,
           rimcol=(190, 220, 245), rimk=0.85)
    brasas(f, tl, n=10, seed=5, col=(200, 220, 240), k=0.3, y0=180, y1=920, vx=10)
    if tl > d - 1.15:                                                       # fade to black
        k = clamp((d - tl) / 1.15)
        f *= k * k
    fin(f, bloom=0.47, sat=1.1)
