#!/usr/bin/env python3
"""Fait bouger la souris en continu, comme une main humaine, pour empêcher
la mise en veille des écrans. Session X11 uniquement, aucune dépendance.

Lancer :  python3 mouse_move.py        Arrêter : Ctrl+C
Dès que vous bougez la souris vous-même, le programme vous laisse la main
et reprend quand elle est immobile depuis quelques secondes.
"""
import ctypes
import math
import os
import random
import sys
import time

SPEED = (500, 1100)   # vitesse moyenne d'un trajet, en px/s (tirée au hasard)
PAUSE = (0.05, 0.4)   # pause entre deux trajets, en secondes
MARGIN = 40           # les destinations restent à cette distance des bords
EDGE = 5              # la trajectoire ne touche jamais les bords (coins actifs)
USER_IDLE = 3.0       # secondes d'immobilité avant de reprendre la main
HZ = 100              # positions envoyées par seconde


class XineramaScreenInfo(ctypes.Structure):
    _fields_ = [("number", ctypes.c_int), ("x", ctypes.c_short),
                ("y", ctypes.c_short), ("w", ctypes.c_short), ("h", ctypes.c_short)]


c_int_p = ctypes.POINTER(ctypes.c_int)
c_ulong_p = ctypes.POINTER(ctypes.c_ulong)

x11 = ctypes.CDLL("libX11.so.6")
xtst = ctypes.CDLL("libXtst.so.6")
xinerama = ctypes.CDLL("libXinerama.so.1")

x11.XOpenDisplay.restype = ctypes.c_void_p
x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
x11.XDefaultRootWindow.restype = ctypes.c_ulong
x11.XDefaultRootWindow.argtypes = [ctypes.c_void_p]
x11.XDisplayWidth.argtypes = x11.XDisplayHeight.argtypes = [ctypes.c_void_p, ctypes.c_int]
x11.XQueryPointer.argtypes = [ctypes.c_void_p, ctypes.c_ulong, c_ulong_p, c_ulong_p,
                              c_int_p, c_int_p, c_int_p, c_int_p,
                              ctypes.POINTER(ctypes.c_uint)]
x11.XFlush.argtypes = [ctypes.c_void_p]
x11.XFree.argtypes = [ctypes.c_void_p]
xtst.XTestFakeMotionEvent.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int,
                                      ctypes.c_int, ctypes.c_ulong]
xinerama.XineramaQueryScreens.restype = ctypes.POINTER(XineramaScreenInfo)
xinerama.XineramaQueryScreens.argtypes = [ctypes.c_void_p, c_int_p]

dpy = None
root = None


def pointer():
    """Position actuelle de la souris."""
    win, child, mask = ctypes.c_ulong(), ctypes.c_ulong(), ctypes.c_uint()
    x, y, wx, wy = ctypes.c_int(), ctypes.c_int(), ctypes.c_int(), ctypes.c_int()
    x11.XQueryPointer(dpy, root, win, child, x, y, wx, wy, mask)
    return x.value, y.value


def move(x, y):
    """Déplace la souris et renvoie la position réellement atteinte."""
    # XTest simule un vrai périphérique : le compteur d'inactivité est remis à zéro.
    xtst.XTestFakeMotionEvent(dpy, -1, x, y, 0)
    x11.XFlush(dpy)
    return pointer()


def monitors():
    """Rectangles (x, y, largeur, hauteur) des écrans branchés en ce moment."""
    count = ctypes.c_int()
    infos = xinerama.XineramaQueryScreens(dpy, count)
    if not infos:
        return [(0, 0, x11.XDisplayWidth(dpy, 0), x11.XDisplayHeight(dpy, 0))]
    rects = [(i.x, i.y, i.w, i.h) for i in infos[:count.value]]
    x11.XFree(infos)
    return rects


def wait_until_released():
    """L'utilisateur a pris la souris : attendre qu'elle soit immobile."""
    here, since = pointer(), time.monotonic()
    while time.monotonic() - since < USER_IDLE:
        time.sleep(0.1)
        now = pointer()
        if now != here:
            here, since = now, time.monotonic()
    return here


def glide(start, end, box):
    """Va de start à end sur une courbe, avec accélération puis freinage."""
    (sx, sy), (ex, ey) = start, end
    duration = math.dist(start, end) / random.uniform(*SPEED) + 0.15
    # Point de contrôle décalé sur le côté : la trajectoire est légèrement courbe.
    bend = random.uniform(-0.2, 0.2)
    cx = (sx + ex) / 2 - (ey - sy) * bend
    cy = (sy + ey) / 2 + (ex - sx) * bend
    left, top, right, bottom = box

    here, t0 = start, time.monotonic()
    while True:
        if pointer() != here:
            return wait_until_released()
        t = min((time.monotonic() - t0) / duration, 1.0)
        e = t * t * t * (t * (6 * t - 15) + 10)   # départ et arrivée en douceur
        x = (1 - e) ** 2 * sx + 2 * (1 - e) * e * cx + e * e * ex
        y = (1 - e) ** 2 * sy + 2 * (1 - e) * e * cy + e * e * ey
        here = move(min(max(round(x), left + EDGE), right - EDGE),
                    min(max(round(y), top + EDGE), bottom - EDGE))
        if t >= 1.0:
            return here
        time.sleep(1 / HZ)


def main():
    global dpy, root
    if os.environ.get("XDG_SESSION_TYPE") == "wayland":
        sys.exit("Session Wayland détectée : ce programme ne fonctionne que sous X11.")
    dpy = x11.XOpenDisplay(None)
    if not dpy:
        sys.exit("Impossible de se connecter au serveur X (variable DISPLAY ?).")
    root = x11.XDefaultRootWindow(dpy)

    print("Souris en mouvement — Ctrl+C pour arrêter.")
    here = pointer()
    try:
        while True:
            rects = monitors()
            box = (min(r[0] for r in rects), min(r[1] for r in rects),
                   max(r[0] + r[2] for r in rects), max(r[1] + r[3] for r in rects))
            x, y, w, h = random.choice(rects)
            target = (x + random.randint(MARGIN, w - MARGIN),
                      y + random.randint(MARGIN, h - MARGIN))
            here = glide(here, target, box)
            time.sleep(random.uniform(*PAUSE))
    except KeyboardInterrupt:
        print("\nArrêté.")


if __name__ == "__main__":
    main()
