"""Silhuetas genéricas (originais, desenhadas em código): pessoa, ave, barco e composição de sprites RGBA."""
from __future__ import annotations

import math

import numpy as np
from scipy.ndimage import gaussian_filter

from .canvas import R
from .config import H, W
from .efeitos import sombra

INK = (8, 8, 12)
RIM = (255, 168, 84)


def pessoa(f, x, y, s=1.0, col=INK, walk=0.0, bob=0.0, rimcol=(255, 190, 110), rimk=1.0,
           shadow=True, alpha=1.0, facing=1, marcha=1.0):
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
    # tronco de perfil: ombro -> quadril, frente e costas
    acc(r.poly([(sho[0] - 15 * s * d, sho[1] - 6 * s), (sho[0] + 14 * s * d, sho[1] - 2 * s),
                (hip[0] + 13 * s * d, hip[1] + 8 * s), (hip[0] - 14 * s * d, hip[1] + 8 * s)], col, a=alpha))
    # pescoço + cabeça de perfil com nariz
    hx, hy = sho[0] + 5 * s * d, y - 214 * s
    acc(r.line([(sho[0], sho[1]), (hx - 2 * s * d, hy + 16 * s)], col, 13 * s, a=alpha))
    acc(r.ell(hx, hy, 19 * s, 23 * s, col, a=alpha))
    acc(r.poly([(hx + 13 * s * d, hy - 3 * s), (hx + 23 * s * d, hy + 3 * s),
                (hx + 12 * s * d, hy + 8 * s)], col, a=alpha))
    # membros próximos por cima do tronco
    leg(walk, col, 19 * s, 9 * s)
    arm(walk + math.pi, col, 13 * s, 3 * s * d)
    if rimk and M[0] is not None: r.rim(M[0], rimcol, rimk * alpha, 4)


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
