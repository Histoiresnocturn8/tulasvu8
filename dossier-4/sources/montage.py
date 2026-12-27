"""python3 montage.py [--preview] : preview -> sheet.jpg, sinon video.mp4 (images de shots.js + voix.mp3)."""
import json, subprocess, sys, wave
from multiprocessing import get_context
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FPS, SR = 30, 44100
W, H = 1080, 1920
P = json.load(open('pos.json'))
F = lru_cache(None)(lambda s: ImageFont.truetype('Poppins-Bold.ttf', s))
INK, YEL, RED = (24, 26, 32), (255, 210, 30), (232, 44, 60)
CREAM = (241, 237, 228)
UP = 76                                 # décalage du décor vers le haut
WIN = (30, 345, 1050, 1600)             # fenêtre du décor, sur fond crème

# (début, fin) de chaque phrase dans voix.mp3
VO = {'intro': (0, 4.25), 'n1': (6.1, 9.25), 'q': (10.62, 11.85), 'hint': (13.17, 15.65), 'r1': (16.7, 18.8),
      'n2': (20.05, 22.9), 'r2': (24.0, 25.65), 'n3': (26.86, 28.8), 'n3b': (29.79, 32.9), 'r3': (33.97, 35.85),
      'n4': (36.99, 43.35), 'r4': (44.32, 47.5), 'fin': (48.57, 52.77)}
# (début dans la phrase, sous-titre)
TXT = {'intro': [(0, 'Attention, ce lac est un menteur.'), (2.6, 'Trouve ce qui cloche dans le reflet !')],
       'n1': [(0, 'Niveau 1'), (1.1, 'Compare bien le village et son reflet.')],
       'r1': [(0, "Le voilier part dans l'autre sens !")],
       'n2': [(0, 'Niveau 2'), (.95, 'Cette fois, il va falloir compter.')],
       'r2': [(0, "Il manque un oiseau dans l'eau !")],
       'n3': [(0, 'Niveau 3, sans indice !')],
       'n3b': [(0, 'Rien ne manque.'), (1.15, 'Mais un petit détail est faux.')],
       'r3': [(0, "L'horloge ne donne pas la même heure !")],
       'n4': [(0, 'Niveau 4, sans indice !'), (2.2, "La nuit, les fenêtres s'allument."), (4.25, "Mais l'une d'elles ne s'allume que dans l'eau.")],
       'r4': [(0, "C'est elle !"), (.95, 'Dans la vraie maison, il fait toujours noir.')],
       'fin': [(0, 'Ton score sur 4 ?'), (1.2, 'Écris-le en commentaire'), (2.45, 'et abonne-toi pour le prochain défi !')]}

def rounded(box, r):
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rounded_rectangle(box, r, fill=255)
    return m
WMASK = rounded(WIN, 44)

@lru_cache(30)
def shot(n):
    im = Image.new('RGB', (W, H), CREAM); im.paste(Image.open(f'shots/{n}.jpg').convert('RGB'), (0, -UP))
    return im

def center(d, y, text, font, fill, box=None, pad=(30, 14), r=26):
    lines = ['']
    for w in text.split():
        t = (lines[-1] + ' ' + w).strip()
        if d.textlength(t, font=font) > 860 and lines[-1]: lines.append(w)
        else: lines[-1] = t
    for line in lines:
        w = d.textlength(line, font=font); h = font.size * 1.25
        if box: d.rounded_rectangle((540 - w/2 - pad[0], y - pad[1], 540 + w/2 + pad[0], y + h + pad[1]), r, fill=box)
        d.text((540 - w/2, y), line, font=font, fill=fill)
        y += h + pad[1]*2 + 6

@lru_cache(None)
def zone(level):
    x = P[str(level)][0]
    return (int(x - 190), 535, int(x + 190), 1580)

@lru_cache(None)
def dim_mask(level):
    m = Image.new('L', (W, H), 165); ImageDraw.Draw(m).rounded_rectangle(zone(level), 24, fill=0)
    return m.filter(ImageFilter.GaussianBlur(6))

def lens(im, level, s):
    """Deux loupes : le vrai détail en haut, son reflet en bas."""
    x, ya, _, yb = P[str(level)]; ya -= UP; yb -= UP
    R, zoom = 165, 2.0 if level == 2 else 1.5
    gap = max(0, 2*R + 70 - (yb - ya)) / 2
    q = R / zoom
    src = im.copy()
    for y, cy, tag in [(ya, max(ya - gap, 690), 'VRAI'), (yb, min(yb + gap, 1395), 'REFLET')]:
        r = int(R * s); cx = min(max(x, R + 60), W - R - 60)
        part = src.crop((int(x-q), int(y-q), int(x+q), int(y+q))).resize((2*r, 2*r), Image.LANCZOS)
        m = Image.new('L', (2*r, 2*r), 0); ImageDraw.Draw(m).ellipse((0, 0, 2*r-1, 2*r-1), fill=255)
        im.paste(part, (int(cx-r), int(cy-r)), m)
        d = ImageDraw.Draw(im)
        d.ellipse((cx-r-12, cy-r-12, cx+r+12, cy+r+12), outline='white', width=28)
        d.ellipse((cx-r-6, cy-r-6, cx+r+6, cy+r+6), outline=RED, width=16)
        side = -1 if cx > 540 else 1; tx = cx + side * (r + 105)
        d.rounded_rectangle((tx-85, cy-32, tx+85, cy+32), 20, fill=INK)
        d.text((tx, cy), tag, font=F(36), fill='white', anchor='mm')

def frame(img, level, cap, count=None, total=8, hint=0, zoom=0, big=None, prev=None, slide=1):
    im = shot(img).copy()
    if slide < 1:                       # changement de niveau : le nouveau décor glisse
        o = int(W * (1 - slide) ** 3); im = Image.new('RGB', (W, H))
        im.paste(shot(img), (o, 0)); im.paste(shot(prev), (o - W, 0))
    if hint:
        im.paste(INK, (0, 0), dim_mask(level).point(lambda v: int(v * hint)))
        if hint > .5: ImageDraw.Draw(im).rounded_rectangle(zone(level), 24, outline=YEL, width=10)
    if zoom: lens(im, level, zoom)
    im = Image.composite(im, Image.new('RGB', (W, H), CREAM), WMASK)
    d = ImageDraw.Draw(im)
    center(d, 150, 'DOSSIER 004 · LE LAC', F(42), INK)
    if level: center(d, 248, f'NIVEAU {level}/4', F(58), INK, box=YEL)
    if count is not None:
        left = str(int(np.ceil(count)))
        d.ellipse((470, 372, 610, 512), fill=INK)
        d.arc((478, 380, 602, 504), -90, -90 + 360*count/total, fill=YEL, width=12)
        d.text((540 - d.textlength(left, font=F(66))/2, 393), left, font=F(66), fill='white')
    if big: center(d, 385, big, F(62), 'white', box=RED)
    if cap: center(d, 1650, cap, F(52), 'white', box=INK)
    return im

def caption(seg, t):
    if t > VO[seg][1] - VO[seg][0] + .6: return None
    return [x for at, x in TXT[seg] if t >= at or at == 0][-1]

scenes, voices, sfx = [], [], []
clock = 0.0
def add(dur, fn, vo=None):
    global clock
    if vo: voices.append((vo, clock + .1))
    scenes.append((clock, dur, fn)); clock += dur

def pic(level, now):                    # image du décor à l'instant `now` (vagues en continu)
    n = int(now * FPS + 1e-3)
    return f's{level}_{(n - N4) % 192:03d}' if level == 4 else f's{level}_{n % 96:03d}'
N4 = 0                                  # calage : la fenêtre menteuse est allumée au début de la réponse
grow = lambda t: min(1, .4 + 2.4 * t) if t < .25 else 1

def search(dur, img, level, cap, left=0):
    # left : l'indice s'allume left secondes avant la réponse (0 = pas d'indice)
    for k in range(int(dur)): sfx.append(('tick', clock + k))
    if left: sfx.append(('hint', clock + dur - left))
    add(dur, lambda t: frame(img(t), level, "Indice : la zone éclairée !" if t > dur - left else cap, count=max(dur - t, .001),
                             total=dur, hint=min(1, max(0, t - dur + left) * 4) if left else 0))

add(4.6, lambda t: frame(pic(1, t), 0, caption('intro', t - .1), big='LE REFLET MENT'), 'intro')
for lv, dur, look, left, label in [(1, 3.6, 8, 3, 'MAUVAIS SENS !'), (2, 3.3, 10, 3, 'UN OISEAU EN MOINS !'),
                                   (3, 5.4, 12, 0, 'MAUVAISE HEURE !'), (4, 6.6, 14, 0, 'CETTE FENÊTRE !')]:
    s0 = clock
    sfx.append(('whoosh', clock))
    if lv == 3: voices.append(('n3b', clock + 2.2))
    add(dur, lambda t, l=lv, s=s0: frame(pic(l, s + t), l, caption('n3b', t - 2.2) if l == 3 and t > 2.15 else caption(f'n{l}', t - .1),
                                         prev=pic(l - 1, s + t) if l > 1 else None, slide=t / .5 if l > 1 else 1), f'n{lv}')
    voices.append(('q', clock + .1))
    if left: voices.append(('hint', clock + look - left))
    search(look, lambda t, l=lv, s=clock: pic(l, s + t), lv, "Où est l'erreur ?" if lv < 4 else 'Quelle fenêtre ment ?', left)
    sfx.append(('ding', clock))
    if lv == 4: N4 = int(clock * FPS + 1e-3) - 24
    add(3.4 if lv < 4 else 4.2, lambda t, l=lv, lab=label, s=clock: frame(pic(l, s + t), l, caption(f'r{l}', t - .1), zoom=grow(t), big=lab), f'r{lv}')
add(5.6, lambda t, s=clock: frame(pic(4, s + t), 0, caption('fin', t - .1), big='TON SCORE ? /4'), 'fin')

# ---- son ----
N = int(clock * SR) + SR
mix = np.zeros(N, np.float32)
def put(x, at, g=1.0):
    i = int(at * SR); x = x[:N - i]; mix[i:i+len(x)] += x * g
t = lambda d: np.arange(int(d*SR)) / SR
def tone(f, d, k): x = t(d); return np.sin(2*np.pi*f*x) * np.exp(-k*x)
rng = np.random.default_rng(1)
FX = {'tick': (tone(1800, .08, 60), .22),
      'ding': (tone(1047, .9, 5) + .6*tone(1568, .9, 6), .22),
      'hint': (np.concatenate([tone(784, .12, 12), tone(1175, .6, 7)]), .2),
      'whoosh': (np.convolve(rng.standard_normal(int(.5*SR)), np.ones(30)/30, 'same') * np.sin(np.pi*t(.5)/.5)**2, .5)}
for name, at in sfx: put(FX[name][0], at, FX[name][1])
notes = [261.6, 329.6, 392.0, 329.6, 220.0, 261.6, 329.6, 261.6]
i = 0
while i * .4 < clock:
    f = notes[i % 8]
    put(tone(f, .5, 9) + .3*tone(2*f, .5, 12), i * .4, .055)
    if i % 4 == 0: put(tone(f / 4, 1.4, 2.5), i * .4, .09)
    i += 1
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'voix.mp3', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
v = np.frombuffer(raw, np.float32)
for seg, at in voices:
    a, b = VO[seg]; x = v[int(a*SR):int(b*SR)].copy(); n = int(.015*SR)
    x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); put(x, at)
with wave.open('son.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1)[:int(clock*SR)] * 32767).astype(np.int16).tobytes())

# ---- image ----
def at(now):
    st, _, fn = [x for x in scenes if x[0] <= now + 1e-6][-1]
    return fn(now - st)
def raw_frame(f): return at(f / FPS).tobytes()
if '--preview' in sys.argv:
    marks = [1.8] + [m for s, d, _ in scenes[1:-1] for m in (s + .15, s + d - .6)] + [clock - 1]
    s = Image.new('RGB', (270*9, 480*((len(marks) + 8)//9)), 'white')
    for k, m in enumerate(marks): s.paste(at(m).resize((270, 480)), ((k % 9)*270, (k//9)*480))
    s.save('sheet.jpg')
else:
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', 'son.wav', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
                          '-af', 'loudnorm=I=-14:TP=-1:LRA=11', '-ar', '44100', '-c:a', 'aac', '-b:a', '192k',
                          '-movflags', '+faststart', '-shortest', 'video.mp4'], stdin=subprocess.PIPE)
    with get_context('fork').Pool(4) as pool:
        for data in pool.imap(raw_frame, range(int(round(clock*FPS))), chunksize=8): p.stdin.write(data)
    p.stdin.close(); assert p.wait() == 0
print('duree', round(clock, 1))
