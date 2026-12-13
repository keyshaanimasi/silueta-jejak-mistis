"""Silhuetas genéricas (originais, desenhadas em código): pessoa, ave, barco e composição de sprites RGBA."""
from __future__ import annotations

import math

import numpy as np
from scipy.ndimage import gaussian_filter

from .canvas import R
from .config import H, S, W
from .efeitos import sombra

INK = (8, 8, 12)
RIM = (255, 168, 84)


def _topi(r, hx, hy, s, d, col, alpha):
    """Topi caping pet (identitas tokoh): kubah + lidah ke arah hadap. Mengembalikan mask."""
    m = r.pie(hx, hy - 4 * s, 21 * s, 20 * s, 180, 360, col, a=alpha)
    m2 = r.line([(hx - 4 * s * d, hy - 6 * s), (hx + 34 * s * d, hy - 2 * s)], col, 7 * s, a=alpha)
    return m, m2


def _ransel(r, sho, hip, s, d, col, alpha, bounce=0.0):
    """Ransel di punggung (sisi berlawanan arah hadap) + tali di dada. Mengembalikan mask."""
    bx = sho[0] - 30 * s * d; by = (sho[1] + hip[1]) / 2 + bounce
    m = r.poly([(bx - 17 * s, by - 34 * s), (bx + 17 * s, by - 34 * s),
                (bx + 19 * s, by + 30 * s), (bx - 19 * s, by + 30 * s)], col, a=alpha)
    m2 = r.ell(bx, by - 34 * s, 17 * s, 9 * s, col, a=alpha)
    m3 = r.line([(sho[0] + 8 * s * d, sho[1] + 6 * s), (hip[0] - 6 * s * d, hip[1] - 4 * s)], col, 6 * s, a=alpha)
    return m, m2, m3


def pessoa(f, x, y, s=1.0, col=INK, walk=0.0, bob=0.0, rimcol=(255, 190, 110), rimk=1.0,
           shadow=True, alpha=1.0, facing=1, marcha=1.0, topi=False, ransel=False, peci=False):
    """Silhueta humana de perfil (de lado), pés em (x, y).

    walk = fase da passada (radianos); marcha = amplitude da marcha 0..1
    (0 = parado, pernas juntas e braços caídos; a transição marcha 1->0
    faz a figura parar suavemente mesmo com a fase congelada).
    facing = 1 olha/anda para a direita, -1 para a esquerda.
    alpha = opacidade 0..1 (fade-in/out de aparições, sem pop-in).
    Para os pés não deslizarem no chão: velocidade do corpo v ≈ 2*A*ω/π,
    com A = 48*s (meia passada) e ω = d(walk)/dt.
    """
    if alpha <= 0.003: return
    alpha = min(1.0, alpha); marcha = min(1.0, max(0.0, marcha))
    d = 1 if facing >= 0 else -1
    r = R(f, x - 120 * s, y - 290 * s, x + 120 * s, y + 60 * s)
    if not r.ok: return
    if shadow: sombra(f, x, y + 4 * s, 52 * s, 8 * s, 0.5 * alpha)
    # sobe/desce do corpo a cada passada (dois por ciclo), só em marcha
    y = y + bob - abs(math.sin(walk)) * 5 * s * marcha
    far = tuple(c + (34 - c) * 0.38 for c in col)      # membros distantes, um tom acima
    M = [None]
    def acc(m):
        if m is not None and not isinstance(m, int):
            M[0] = m if M[0] is None else np.maximum(M[0], m)
    hip = (x, y - 108 * s)
    lean = 7 * s * marcha * d                          # tronco inclina para a frente ao andar
    sho = (x + lean, y - 186 * s)
    A = 48 * s * marcha                                # meia passada
    def leg(ph, colr, wdt, apart):
        fx = x + A * math.sin(ph) * d + apart * (1 - marcha) * d
        fy = y - 17 * s * marcha * max(0.0, math.cos(ph))   # pé levanta no balanço
        bend = (7 + 20 * marcha * max(0.0, math.cos(ph))) * s * d
        knee = ((hip[0] + fx) / 2 + bend, (hip[1] + fy) / 2 + 4 * s)
        acc(r.line([hip, knee, (fx, fy - 6 * s)], colr, wdt, a=alpha))
        acc(r.line([(fx - 4 * s * d, fy - 3 * s), (fx + 15 * s * d, fy - 2 * s)], colr, 8 * s, a=alpha))
    def arm(ph, colr, wdt, ox):
        hx = sho[0] + ox + 40 * s * marcha * math.sin(ph) * d
        hy = y - 96 * s - 6 * s * marcha * max(0.0, math.cos(ph))
        elb = ((sho[0] + hx) / 2 - 13 * s * d, (sho[1] + hy) / 2 + 6 * s)
        acc(r.line([(sho[0] + ox, sho[1] + 4 * s), elb, (hx, hy)], colr, wdt, a=alpha))
    # membros distantes primeiro (perna e braço do lado oposto ao da câmera)
    leg(walk + math.pi, far, 17 * s, -9 * s)
    arm(walk, far, 12 * s, -5 * s * d)
    if ransel:
        for m in _ransel(r, sho, hip, s, d, col, alpha,
                         bounce=math.sin(walk * 2 - 0.7) * 3 * s * marcha): acc(m)
    # tronco de perfil: ombro -> quadril, frente e costas
    acc(r.poly([(sho[0] - 14 * s * d, sho[1] - 6 * s), (sho[0] + 13 * s * d, sho[1] - 2 * s),
                ((sho[0] + hip[0]) / 2 + 11 * s * d, (sho[1] + hip[1]) / 2),
                (hip[0] + 10 * s * d, hip[1] + 8 * s), (hip[0] - 11 * s * d, hip[1] + 8 * s),
                ((sho[0] + hip[0]) / 2 - 13 * s * d, (sho[1] + hip[1]) / 2 - 6 * s)], col, a=alpha))
    # pescoço + cabeça de perfil com nariz
    hx, hy = sho[0] + 5 * s * d, y - 214 * s
    acc(r.line([(sho[0], sho[1]), (hx - 2 * s * d, hy + 16 * s)], col, 13 * s, a=alpha))
    acc(r.ell(hx, hy, 19 * s, 23 * s, col, a=alpha))
    acc(r.poly([(hx + 13 * s * d, hy - 3 * s), (hx + 23 * s * d, hy + 3 * s),
                (hx + 12 * s * d, hy + 8 * s)], col, a=alpha))
    if topi:
        for m in _topi(r, hx, hy, s, d, col, alpha): acc(m)
    if peci:  # peci hitam (identitas tetangga): trapesium rata di atas kepala
        acc(r.poly([(hx - 19 * s, hy - 14 * s), (hx - 15 * s, hy - 34 * s),
                    (hx + 16 * s, hy - 34 * s), (hx + 20 * s, hy - 14 * s)], col, a=alpha))
    # membros próximos por cima do tronco
    leg(walk, col, 19 * s, 9 * s)
    arm(walk + math.pi, col, 13 * s, 3 * s * d)
    if rimk and M[0] is not None: r.rim(M[0], rimcol, rimk * alpha, 4)


def _acc_factory():
    M = [None]
    def acc(m):
        if m is not None and not isinstance(m, int):
            M[0] = m if M[0] is None else np.maximum(M[0], m)
    return M, acc


def pessoa_duduk(f, x, y, s=1.0, col=INK, facing=1, rimcol=(255, 190, 110), rimk=1.0,
                 alpha=1.0, napas=0.0, topi=True, ransel_samping=True, toleh=0.0):
    """Duduk di lantai memeluk lutut (profil samping), alas duduk di (x, y).

    napas = fase napas (rad): bahu/kepala naik-turun halus. Ransel ditaruh di
    lantai di belakang punggung sebagai penanda identitas yang konsisten.
    """
    if alpha <= 0.003: return
    alpha = min(1.0, alpha); d = 1 if facing >= 0 else -1
    r = R(f, x - 190 * s, y - 300 * s, x + 190 * s, y + 50 * s)
    if not r.ok: return
    sombra(f, x + 6 * s * d, y + 5 * s, 86 * s, 9 * s, 0.5 * alpha)
    far = tuple(c + (34 - c) * 0.38 for c in col)
    M, acc = _acc_factory()
    br = math.sin(napas) * 2.2 * s                      # napas
    hip = (x - 16 * s * d, y - 40 * s)
    sho = (x + 20 * s * d, y - 152 * s + br)            # membungkuk ke lutut
    knee = (x + 56 * s * d, y - 92 * s)
    ankle = (x + 50 * s * d, y - 10 * s)
    if ransel_samping:                                  # ransel di lantai, belakang punggung
        bx, by = x - 92 * s * d, y - 42 * s
        acc(r.poly([(bx - 30 * s, y), (bx - 30 * s, by - 26 * s), (bx + 30 * s, by - 26 * s),
                    (bx + 32 * s, y)], col, a=alpha))
        acc(r.ell(bx, by - 26 * s, 30 * s, 13 * s, col, a=alpha))
        acc(r.line([(bx - 30 * s, by + 2 * s), (bx + 31 * s, by + 2 * s)], far, 5 * s, a=alpha))
        acc(r.poly([(bx - 22 * s, y - 34 * s), (bx + 22 * s, y - 34 * s),
                    (bx + 22 * s, y - 6 * s), (bx - 22 * s, y - 6 * s)], far, a=alpha * 0.55))
        acc(r.line([(bx - 14 * s, by - 30 * s), (bx - 14 * s, y - 4 * s)], far, 4 * s, a=alpha))
        acc(r.line([(bx + 14 * s, by - 30 * s), (bx + 14 * s, y - 4 * s)], far, 4 * s, a=alpha))
    # kaki jauh (sedikit di belakang), lalu kaki dekat: paha naik ke lutut, betis turun ke telapak
    for off, colr, wdt in ((-13 * s * d, far, 17 * s), (0.0, col, 19 * s)):
        k2 = (knee[0] + off, knee[1] + abs(off) * 0.25); a2 = (ankle[0] + off, ankle[1])
        acc(r.line([hip, k2], colr, wdt, a=alpha))
        acc(r.line([k2, a2], colr, wdt - 2 * s, a=alpha))
        acc(r.line([(a2[0] - 5 * s * d, y - 4 * s), (a2[0] + 20 * s * d, y - 3 * s)], colr, 8 * s, a=alpha))
    # torso membungkuk: punggung melengkung dari pinggul ke bahu
    acc(r.poly([(hip[0] - 20 * s * d, hip[1] + 10 * s), (x - 26 * s * d, y - 108 * s + br),
                (sho[0] - 13 * s * d, sho[1] - 8 * s), (sho[0] + 16 * s * d, sho[1] + 2 * s),
                (x + 30 * s * d, y - 96 * s), (hip[0] + 18 * s * d, hip[1] + 12 * s)], col, a=alpha))
    # lengan memeluk lutut: bahu -> siku di luar lutut -> tangan menggenggam betis
    for off, colr, wdt in ((-9 * s * d, far, 12 * s), (4 * s * d, col, 13 * s)):
        elb = (knee[0] + 22 * s * d + off, knee[1] + 16 * s)
        hand = (ankle[0] - 16 * s * d + off, y - 34 * s)
        acc(r.line([(sho[0] + off, sho[1] + 6 * s), elb, hand], colr, wdt, a=alpha))
    # kepala menunduk ke arah lutut + topi
    hx, hy = sho[0] + (22 - 10 * toleh) * s * d, sho[1] - (26 - 6 * toleh) * s + br * 0.7
    acc(r.line([(sho[0], sho[1]), (hx - 4 * s * d, hy + 15 * s)], col, 13 * s, a=alpha))
    acc(r.ell(hx, hy, 19 * s, 23 * s, col, a=alpha))
    nl = 1 - 0.75 * toleh
    acc(r.poly([(hx + 13 * s * d, hy - 1 * s), (hx + (13 + 10 * nl) * s * d, hy + 6 * s),
                (hx + 12 * s * d, hy + 10 * s)], col, a=alpha))
    if topi:
        for m in _topi(r, hx, hy + 2 * s, s, d, col, alpha): acc(m)
    if rimk and M[0] is not None: r.rim(M[0], rimcol, rimk * alpha, 4)


def pessoa_lari(f, x, y, s=1.0, col=INK, fase=0.0, facing=1, rimcol=(190, 215, 255),
                rimk=1.0, alpha=1.0, topi=True, ransel=True):
    """Berlari profil samping: langkah lebar, badan condong, lengan menekuk memompa,
    fase melayang, ransel memantul tertinggal dari badan. Kaki di sekitar (x, y)."""
    if alpha <= 0.003: return
    alpha = min(1.0, alpha); d = 1 if facing >= 0 else -1
    r = R(f, x - 200 * s, y - 320 * s, x + 200 * s, y + 60 * s)
    if not r.ok: return
    sombra(f, x, y + 5 * s, 62 * s, 8 * s, 0.45 * alpha)
    far = tuple(c + (34 - c) * 0.38 for c in col)
    M, acc = _acc_factory()
    air = max(0.0, math.sin(fase * 2)) * 11 * s         # melayang dua kali per siklus
    yb = y - air
    hip = (x, yb - 116 * s)
    sho = (x + 36 * s * d, yb - 192 * s)                # condong jauh ke depan
    A = 80 * s                                          # setengah langkah lari
    def leg(ph, colr, wdt):
        fx = x + A * math.sin(ph) * d
        fy = yb - 52 * s * max(0.0, math.cos(ph))       # tumit terangkat tinggi saat ayun
        bend = (10 + 46 * max(0.0, math.cos(ph))) * s * d
        knee = ((hip[0] + fx) / 2 + bend, (hip[1] + fy) / 2 + 8 * s)
        acc(r.line([hip, knee, (fx, fy - 7 * s)], colr, wdt, a=alpha))
        acc(r.line([(fx - 5 * s * d, fy - 4 * s), (fx + 17 * s * d, fy - 3 * s)], colr, 8 * s, a=alpha))
    def arm(ph, colr, wdt, ox):
        # lengan menekuk ~90 derajat, tangan memompa antara dada dan pinggul
        hx = sho[0] + ox + 34 * s * math.sin(ph) * d
        hy = yb - 128 * s - 16 * s * max(0.0, math.sin(ph))
        elb = (sho[0] + ox - 26 * s * d, yb - 124 * s)
        acc(r.line([(sho[0] + ox, sho[1] + 5 * s), elb, (hx, hy)], colr, wdt, a=alpha))
    leg(fase + math.pi, far, 17 * s)
    arm(fase, far, 12 * s, -5 * s * d)
    if ransel:
        for m in _ransel(r, sho, hip, s, d, col, alpha,
                         bounce=math.sin(fase * 2 - 0.9) * 6 * s): acc(m)
    acc(r.poly([(sho[0] - 15 * s * d, sho[1] - 6 * s), (sho[0] + 14 * s * d, sho[1] - 1 * s),
                ((sho[0] + hip[0]) / 2 + 11 * s * d, (sho[1] + hip[1]) / 2),
                (hip[0] + 11 * s * d, hip[1] + 9 * s), (hip[0] - 12 * s * d, hip[1] + 9 * s),
                ((sho[0] + hip[0]) / 2 - 14 * s * d, (sho[1] + hip[1]) / 2 - 6 * s)], col, a=alpha))
    hx, hy = sho[0] + 10 * s * d, yb - 222 * s
    acc(r.line([(sho[0], sho[1]), (hx - 3 * s * d, hy + 16 * s)], col, 13 * s, a=alpha))
    acc(r.ell(hx, hy, 19 * s, 23 * s, col, a=alpha))
    acc(r.poly([(hx + 13 * s * d, hy - 3 * s), (hx + 23 * s * d, hy + 3 * s),
                (hx + 12 * s * d, hy + 8 * s)], col, a=alpha))
    if topi:
        for m in _topi(r, hx, hy, s, d, col, alpha): acc(m)
    leg(fase, col, 19 * s)
    arm(fase + math.pi, col, 13 * s, 3 * s * d)
    if rimk and M[0] is not None: r.rim(M[0], rimcol, rimk * alpha, 4)


def hantu(f, x, y, s=1.0, col=(5, 6, 9), alpha=1.0, rimcol=(150, 190, 220), rimk=0.8,
          mata=1.0, goyang=0.0):
    """Sosok hantu rambut panjang menghadap kamera, diam menatap: satu titik mata
    merah menyala di balik rambut. Alas di (x, y); goyang = fase ayunan halus."""
    if alpha <= 0.003: return
    alpha = min(1.0, alpha)
    r = R(f, x - 150 * s, y - 330 * s, x + 150 * s, y + 40 * s)
    if not r.ok: return
    sombra(f, x, y + 5 * s, 58 * s, 8 * s, 0.4 * alpha)
    M, acc = _acc_factory()
    sw = math.sin(goyang) * 4 * s
    hx, hy = x + sw, y - 238 * s                        # kepala
    # badan: bahu sempit melebar ke bawah seperti gaun/kain, ujung menyapu lantai
    acc(r.poly([(hx - 30 * s, y - 196 * s), (hx + 30 * s, y - 196 * s),
                (x + 52 * s, y - 6 * s), (x + 20 * s, y + 2 * s), (x - 14 * s, y - 4 * s),
                (x - 50 * s, y + 2 * s)], col, a=alpha))
    # lengan sangat panjang menggantung, jari-jari kurus
    for sd in (-1, 1):
        sx, sy = hx + 28 * s * sd, y - 192 * s
        ex, ey = x + 56 * s * sd + sw * 0.5, y - 66 * s
        acc(r.line([(sx, sy), (x + 48 * s * sd, y - 128 * s), (ex, ey)], col, 11 * s, a=alpha))
        for fi in range(3):
            acc(r.line([(ex, ey), (ex + (fi - 1) * 7 * s, ey + 20 * s)], col, 3.5 * s, a=alpha))
    # massa rambut panjang bergelombang menutupi wajah sampai pinggang
    pts = []
    for i in range(13):                                 # sisi kiri turun bergelombang
        u = i / 12; pts.append((hx - (30 + 14 * math.sin(u * 9.0 + goyang)) * s * (1 - u * 0.25),
                                hy - 26 * s + u * 168 * s))
    for i in range(12, -1, -1):                         # sisi kanan naik
        u = i / 12; pts.append((hx + (30 + 14 * math.sin(u * 9.0 + 2.1 + goyang)) * s * (1 - u * 0.25),
                                hy - 26 * s + u * 168 * s))
    acc(r.poly(pts, col, a=alpha))
    acc(r.ell(hx, hy - 8 * s, 27 * s, 34 * s, col, a=alpha))   # tengkorak di balik rambut
    if rimk and M[0] is not None: r.rim(M[0], rimcol, rimk * alpha, 4)
    # satu titik mata merah menyala (penanda hantu)
    if mata > 0.02:
        ex, ey = hx - 9 * s, hy - 4 * s
        from .canvas import addglow
        addglow(f, ex, ey, 15 * s, (255, 30, 22), 1.5 * mata * alpha)
        r.ell(ex, ey, 3.6 * s * mata, 3.6 * s * mata, (255, 64, 48), a=min(1.0, alpha * mata))


def bayangan_dinding(f, x, y, s=1.0, alpha=0.5, julur=1.0, col=(12, 7, 5)):
    """Bayangan hantu di dinding: sosok memanjang berlengan sangat panjang menjulur
    ke kiri (ke arah tokoh), tepi kabur seperti bayangan sungguhan. Alas di (x, y),
    julur 0..1 = seberapa jauh lengannya menjulur. Sosoknya sendiri tidak tampil."""
    if alpha <= 0.003: return
    r = R(f, x - 430 * s, y - 460 * s, x + 190 * s, y + 30 * s)
    if not r.ok: return
    hx, hy = x + 30 * s, y - 330 * s                    # kepala bayangan, tinggi memanjang
    reach = (120 + 250 * julur) * s
    def draw(d):
        P = r.P
        d.polygon(P([(x - 34 * s, y), (hx - 26 * s, hy + 40 * s), (hx + 30 * s, hy + 34 * s),
                     (x + 44 * s, y)]), fill=255)                       # badan memanjang
        d.ellipse([(hx - 30 * s - r.x0) * S, (hy - 44 * s - r.y0) * S,
                   (hx + 30 * s - r.x0) * S, (hy + 40 * s - r.y0) * S], fill=255)  # kepala
        for i in range(7):                                      # rambut menjuntai
            a = -0.9 + i * 0.3
            d.line(P([(hx + 26 * s * math.sin(a), hy + 26 * s),
                      (hx + 44 * s * math.sin(a), hy + 128 * s)]), fill=255, width=max(1, int(7 * s * S)))
        sh = (hx - 16 * s, hy + 66 * s)                         # lengan menjulur ke kiri
        hand = (hx - reach, hy + 150 * s + 60 * s * julur)
        elb = ((sh[0] + hand[0]) / 2, sh[1] + 96 * s)
        d.line(P([sh, elb, hand]), fill=255, width=max(1, int(15 * s * S)), joint="curve")
        for fi in range(4):                                     # jari-jari panjang
            d.line(P([hand, (hand[0] - (34 + fi * 7) * s, hand[1] + (fi - 1.5) * 15 * s)]),
                   fill=255, width=max(1, int(4.5 * s * S)))
        d.line(P([(hx + 24 * s, hy + 70 * s), (x + 74 * s, y - 130 * s)]),
               fill=255, width=max(1, int(14 * s * S)))         # lengan lain menggantung
    m = gaussian_filter(r._m(draw), 7)
    r.paint(np.clip(m, 0, 1), col, a=min(1.0, alpha))


def wajah_closeup(f, cx, cy, s=1.0, col=INK, toleh=0.0, mata=1.0, mulut=0.0, kedip=0.0,
                  rimcol=(255, 176, 96), rimk=1.2, alpha=1.0, topi=True):
    """Close-up profil wajah besar memenuhi frame. s=1 -> tinggi kepala ~300 px.
    toleh 0..1: kepala menoleh dari profil penuh ke arah kamera (hidung menyusut,
    mata kedua muncul samar). mata = skala titik mata (membesar saat kaget),
    mulut 0..1 membuka kecil, kedip 0..1 menutup mata."""
    if alpha <= 0.003: return
    alpha = min(1.0, alpha); toleh = min(1.0, max(0.0, toleh))
    r = R(f, cx - 460 * s, cy - 330 * s, cx + 460 * s, cy + 560 * s)
    if not r.ok: return
    M, acc = _acc_factory()
    d = 1
    # bahu + dada memenuhi bagian bawah frame
    acc(r.poly([(cx - 430 * s, cy + 540 * s), (cx - 300 * s, cy + 250 * s), (cx - 90 * s, cy + 190 * s),
                (cx + 130 * s, cy + 205 * s), (cx + 330 * s, cy + 290 * s), (cx + 440 * s, cy + 540 * s)],
               col, a=alpha))
    # leher
    acc(r.poly([(cx - 70 * s, cy + 90 * s), (cx + 60 * s, cy + 95 * s),
                (cx + 75 * s, cy + 230 * s), (cx - 85 * s, cy + 225 * s)], col, a=alpha))
    # tengkorak: elips besar; wajah depan bergeser saat menoleh
    fx = cx + 30 * s - toleh * 46 * s
    acc(r.ell(fx, cy - 40 * s, 152 * s, 205 * s, col, a=alpha))
    # rahang + dagu
    acc(r.poly([(fx - 120 * s, cy + 60 * s), (fx + 118 * s - toleh * 40 * s, cy + 55 * s),
                (fx + 78 * s - toleh * 34 * s, cy + 168 * s), (fx - 40 * s, cy + 185 * s)], col, a=alpha))
    # hidung profil, menyusut saat menoleh ke kamera
    nl = (1 - toleh * 0.78)
    acc(r.poly([(fx + 128 * s, cy - 6 * s), (fx + (128 + 38 * nl) * s, cy + 50 * s),
                (fx + 122 * s, cy + 84 * s)], col, a=alpha))
    if topi:
        acc(r.pie(fx - 14 * s, cy - 132 * s, 168 * s, 84 * s, 180, 360, col, a=alpha))
        acc(r.line([(fx - 44 * s, cy - 146 * s),
                    (fx + (132 + 92 * nl) * s, cy - 122 * s)], col, 20 * s, a=alpha))
    if rimk and M[0] is not None: r.rim(M[0], rimcol, rimk * alpha, 7)
    # titik mata: membesar saat kaget, menutup saat kedip
    ex = fx + (62 - toleh * 30) * s; ey = cy + 6 * s
    er = 4.8 * s * mata
    from .canvas import addglow
    addglow(f, ex, ey, 13 * s * mata, (255, 214, 160), 0.20 * alpha)
    r.ell(ex, ey, er, er * (1 - 0.92 * kedip), (255, 232, 196), a=alpha)
    if toleh > 0.45:                                    # mata kedua muncul saat menoleh
        a2 = alpha * (toleh - 0.45) / 0.55
        r.ell(fx - 58 * s, ey + 4 * s, er * 0.82, er * 0.82 * (1 - 0.92 * kedip),
              (255, 232, 196), a=a2)
    # garis mulut, membuka kecil
    mx = fx + (84 - toleh * 40) * s; my = cy + 128 * s
    if mulut < 0.15:
        r.line([(mx - 34 * s, my), (mx + 30 * s, my + 3 * s)], (255, 196, 150), 5 * s, a=0.75 * alpha)
    else:
        r.ell(mx, my + 7 * s, 11 * s * mulut + 4 * s, 10 * s * mulut + 2 * s,
              (34, 16, 13), a=alpha)
        r.line([(mx - 36 * s, my - 6 * s), (mx + 32 * s, my - 3 * s)], (255, 196, 150),
               5 * s, a=0.6 * alpha)


def ave(f, x, y, s, ph, col=(10, 10, 14)):
    """Ave em voo; ph = fase do bater de asas."""
    r = R(f, x - 40 * s, y - 30 * s, x + 40 * s, y + 30 * s)
    if r.ok:
        w = math.sin(ph) * 10 * s
        r.line([(x - 30 * s, y + w), (x, y - 4 * s), (x + 30 * s, y + w)], col, 3 * s)


def barco(f, x, y, s=1.0, bob=0.0, col=(10, 12, 18)):
    """Navio simples (casco, superstrutura, mastro) com a linha de água em y."""
    r = R(f, x - 260 * s, y - 220 * s, x + 260 * s, y + 80 * s)
    if not r.ok: return
    y = y + bob
    r.poly([(x - 220 * s, y - 20 * s), (x + 240 * s, y - 20 * s), (x + 190 * s, y + 30 * s), (x - 180 * s, y + 30 * s)], col)
    r.poly([(x - 60 * s, y - 20 * s), (x - 60 * s, y - 70 * s), (x + 60 * s, y - 70 * s), (x + 60 * s, y - 20 * s)], col)
    r.poly([(x - 30 * s, y - 70 * s), (x - 30 * s, y - 110 * s), (x + 30 * s, y - 110 * s), (x + 30 * s, y - 70 * s)], col)
    r.line([(x + 120 * s, y - 20 * s), (x + 120 * s, y - 150 * s), (x + 30 * s, y - 190 * s)], col, 5 * s)


def put(f, img, x, y, rimk=1.4, rimcol=RIM, light=(0.85, -0.5), sh=7, a=1.0):
    """Compõe um sprite RGBA (PIL) com img.info['pes'] = (px, py) em (x, y), mais luz de recorte direcional."""
    px, py = img.info.get("pes", (img.width / 2, img.height))
    ox, oy = int(round(x - px)), int(round(y - py))
    A = np.asarray(img, np.float32); h, w = A.shape[:2]
    x0, y0, x1, y1 = max(0, ox), max(0, oy), min(W, ox + w), min(H, oy + h)
    if x1 <= x0 or y1 <= y0 or a <= 0: return ox, oy
    B = A[y0 - oy:y1 - oy, x0 - ox:x1 - ox]; al = B[..., 3] / 255.0 * a; reg = f[y0:y1, x0:x1]
    reg[...] = reg * (1 - al[..., None]) + B[..., :3] * al[..., None]
    if rimk:
        dx = int(round(-light[0] * sh)); dy = int(round(-light[1] * sh))
        e = np.clip(al - np.roll(np.roll(al, dy, 0), dx, 1), 0, 1)
        reg += gaussian_filter(e, 1.3)[..., None] * np.array(rimcol, np.float32) * rimk
    return ox, oy


def pessoa_jongkok(f, x, y, s=1.0, col=INK, facing=1, rimcol=(255, 190, 110), rimk=1.0,
                   alpha=1.0, gerak=0.0, topi=True):
    """Jongkok profil samping (mengemasi tas): lutut menekuk dalam, tumit terangkat,
    badan condong ke depan, lengan menjulur ke bawah-depan. gerak = fase gerakan
    tangan memasukkan barang (0..1 berulang). Alas kaki di (x, y)."""
    if alpha <= 0.003: return
    alpha = min(1.0, alpha); d = 1 if facing >= 0 else -1
    r = R(f, x - 200 * s, y - 300 * s, x + 220 * s, y + 50 * s)
    if not r.ok: return
    sombra(f, x + 8 * s * d, y + 5 * s, 84 * s, 9 * s, 0.5 * alpha)
    far = tuple(c + (34 - c) * 0.38 for c in col)
    M, acc = _acc_factory()
    bob = math.sin(gerak * 6.283) * 3 * s
    hip = (x - 34 * s * d, y - 74 * s + bob)
    sho = (x + 26 * s * d, y - 168 * s + bob)
    knee = (x + 44 * s * d, y - 66 * s)
    ankle = (x - 6 * s * d, y - 12 * s)
    for off, colr, wdt in ((-14 * s * d, far, 17 * s), (0.0, col, 19 * s)):
        k2 = (knee[0] + off, knee[1] + abs(off) * 0.3); a2 = (ankle[0] + off, ankle[1])
        acc(r.line([hip, k2], colr, wdt, a=alpha))
        acc(r.line([k2, a2], colr, wdt - 2 * s, a=alpha))
        acc(r.line([(a2[0] - 6 * s * d, y - 3 * s), (a2[0] + 22 * s * d, y - 2 * s)], colr, 8 * s, a=alpha))
    acc(r.poly([(hip[0] - 18 * s * d, hip[1] + 12 * s), (x - 30 * s * d, y - 128 * s + bob),
                (sho[0] - 13 * s * d, sho[1] - 8 * s), (sho[0] + 16 * s * d, sho[1] + 2 * s),
                (x + 22 * s * d, y - 112 * s + bob), (hip[0] + 16 * s * d, hip[1] + 14 * s)], col, a=alpha))
    for ph, off, colr, wdt in ((0.0, -9 * s * d, far, 12 * s), (0.5, 4 * s * d, col, 13 * s)):
        u = (gerak + ph) % 1.0
        reach = math.sin(u * 6.283) * 26 * s
        hand = (x + (86 + reach) * s * d, y - 46 * s - max(0.0, math.sin(u * 6.283)) * 22 * s)
        elb = (sho[0] + 34 * s * d + off, sho[1] + 62 * s)
        acc(r.line([(sho[0] + off, sho[1] + 6 * s), elb, hand], colr, wdt, a=alpha))
    hx, hy = sho[0] + 24 * s * d, sho[1] - 28 * s
    acc(r.line([(sho[0], sho[1]), (hx - 4 * s * d, hy + 15 * s)], col, 13 * s, a=alpha))
    acc(r.ell(hx, hy, 19 * s, 23 * s, col, a=alpha))
    acc(r.poly([(hx + 13 * s * d, hy - 1 * s), (hx + 23 * s * d, hy + 6 * s),
                (hx + 12 * s * d, hy + 10 * s)], col, a=alpha))
    if topi:
        for m in _topi(r, hx, hy + 2 * s, s, d, col, alpha): acc(m)
    if rimk and M[0] is not None: r.rim(M[0], rimcol, rimk * alpha, 4)
