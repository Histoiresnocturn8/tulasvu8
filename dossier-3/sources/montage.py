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
SHELF = (104, 592, 976, 1478)   # meuble à l'écran, assombri pendant l'indice
BAR = 1.6                       # une mesure de musique = un aller-retour de danse

# (début, fin) de chaque phrase dans voix.mp3
VO = {'intro': (0, 2.9), 'n1': (4.02, 7.1), 'q': (7.8, 8.8), 'hint': (9.77, 12.5), 'r1': (13.23, 14.4),
      'n2': (15.27, 19.1), 'r2': (19.76, 21.6), 'n3': (22.5, 26.95), 'r3': (27.55, 29.0),
      'n4': (29.62, 35.1), 'r4': (35.63, 37.8), 'fin': (38.39, 43.36)}
# (début dans la phrase, sous-titre)
TXT = {'intro': [(0, 'Nouveau défi !'), (1.2, "Cette fois, trouve l'intrus.")],
       'n1': [(0, 'Niveau 1'), (1.1, 'Douze oursons… ou presque !')],
       'r1': [(0, "C'est un lapin !")],
       'n2': [(0, 'Niveau 2'), (1.1, 'Douze robots.'), (2.2, 'Regarde bien leurs têtes.')],
       'r2': [(0, "Celui-ci n'a qu'un seul œil !")],
       'n3': [(0, 'Niveau 3'), (1.1, 'Les canards te regardent.'), (2.55, 'Enfin… presque tous.')],
       'r3': [(0, 'Lui, il dort !')],
       'n4': [(0, 'Niveau 4'), (1.1, 'Les pingouins dansent tous ensemble.'), (3.25, 'Mais un seul se trompe de sens.')],
       'r4': [(0, "C'est lui !"), (.85, "Il danse à l'envers.")],
       'fin': [(0, 'Ton score sur 4 ?'), (1.8, 'Écris-le en commentaire'), (3.05, 'et abonne-toi pour le prochain défi !')]}

@lru_cache(30)
def shot(n):
    return Image.open(f'shots/{n}.jpg').convert('RGB')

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
def dim_mask(level):
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    d.rounded_rectangle(SHELF, 12, fill=150)
    x0, y0, x1, y1 = P['row'][str(level)]
    d.rounded_rectangle((x0, y0, x1, y1), 20, fill=0)
    return m.filter(ImageFilter.GaussianBlur(6))

def lens(im, level, s):
    """Loupe : l'intrus agrandi dans un cercle rouge."""
    x, y = P['odd'][str(level)]
    y -= 18                                  # cadre aussi les oreilles et l'antenne
    R, zoom = int(225 * s), 1.75
    cx, cy = min(max(x, R + 40), W - R - 40), y
    q = R / zoom
    part = im.crop((int(x-q), int(y-q), int(x+q), int(y+q))).resize((2*R, 2*R), Image.LANCZOS)
    m = Image.new('L', (R, R), 0); ImageDraw.Draw(m).ellipse((0, 0, R-1, R-1), fill=255)
    im.paste(part, (int(cx-R), int(cy-R)), m.resize((2*R, 2*R)))
    d = ImageDraw.Draw(im)
    d.ellipse((cx-R-12, cy-R-12, cx+R+12, cy+R+12), outline='white', width=28)
    d.ellipse((cx-R-6, cy-R-6, cx+R+6, cy+R+6), outline=RED, width=16)

def frame(img, level, cap, count=None, total=8, hint=0, zoom=0, big=None):
    im = shot(img).copy()
    if hint:
        im.paste(INK, (0, 0), dim_mask(level).point(lambda v: int(v * hint)))
        x0, y0, x1, y1 = P['row'][str(level)]
        if hint > .5: ImageDraw.Draw(im).rounded_rectangle((x0-6, y0-6, x1+6, y1+6), 24, outline=YEL, width=10)
    if zoom: lens(im, level, zoom)
    d = ImageDraw.Draw(im)
    center(d, 150, 'DOSSIER 003 · LE MAGASIN DE JOUETS', F(42), INK)
    if level: center(d, 248, f'NIVEAU {level}/4', F(58), INK, box=YEL)
    if count is not None:
        left = str(int(np.ceil(count)))
        d.ellipse((470, 372, 610, 512), fill=INK)
        d.arc((478, 380, 602, 504), -90, -90 + 360*count/total, fill=YEL, width=12)
        d.text((540 - d.textlength(left, font=F(66))/2, 393), left, font=F(66), fill='white')
    if big: center(d, 385, big, F(62), 'white', box=RED)
    if cap: center(d, 1640, cap, F(52), 'white', box=INK)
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

loop = lambda name, t, n: f'{name}{int(t * FPS) % n:02d}'
grow = lambda t: min(1, .4 + 2.4 * t) if t < .25 else 1

def search(dur, img, level, cap):
    left = 3.0                              # l'indice s'allume 3 s avant la réponse
    for k in range(int(dur)): sfx.append(('tick', clock + k))
    sfx.append(('hint', clock + dur - left))
    add(dur, lambda t: frame(img(t), level, "Indice : l'étagère éclairée !" if t > dur - left else cap,
                             count=max(dur - t, .001), total=dur, hint=min(1, max(0, t - dur + left) * 4)))

add(3.4, lambda t: frame(loop('m', t, 24), 0, caption('intro', t - .1), big="TROUVE L'INTRUS"), 'intro')
for lv, dur, label in [(1, 3.4, 'UN LAPIN !'), (2, 4.2, 'UN SEUL ŒIL !'), (3, 4.8, 'IL DORT !')]:
    sfx.append(('whoosh', clock))
    add(dur, lambda t, l=lv: frame(f'p{l}_{int(t*FPS):02d}' if t < 1 else f's{l}', l, caption(f'n{l}', t - .1)), f'n{lv}')
    voices.append(('q', clock + .1))
    if lv == 1: voices.append(('hint', clock + 5.0))
    search(8.0, lambda t, l=lv: f's{l}', lv, "Où est l'intrus ?")
    sfx.append(('ding', clock))
    add(3.4, lambda t, l=lv, lab=label: frame(loop(f'h{l}_', t, 24), l, caption(f'r{l}', t - .1), zoom=grow(t), big=lab), f'r{lv}')
# niveau 4 : la danse, calée sur la musique (horloge globale)
sfx.append(('whoosh', clock))
s4 = clock
go = np.ceil((s4 + 1) / BAR - 1e-6) * BAR
def dance(at): return 'p4_%02d' % min(29, int((at - s4) * FPS)) if at < go else loop('d', at - go + 1e-6, 48)
def level4():
    a = clock; add(6.0, lambda t: frame(dance(a + t), 4, caption('n4', t - .1)), 'n4')
    b = clock; search(12.0, lambda t: dance(b + t), 4, 'Qui se trompe de sens ?')
    c = clock; sfx.append(('ding', c))
    add(4.2, lambda t: frame(dance(c + t), 4, caption('r4', t - .1), zoom=grow(t), big="IL DANSE À L'ENVERS !"), 'r4')
    e = clock; add(5.8, lambda t: frame(dance(e + t), 0, caption('fin', t - .1), big='TON SCORE ? /4'), 'fin')
level4()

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
    f, dancing = notes[i % 8], i * .4 >= go - .01
    put(tone(f, .5, 9) + .3*tone(2*f, .5, 12), i * .4, .09 if dancing else .055)
    if i % 4 == 0: put(tone(f / 4, 1.4, 2.5), i * .4, .09)
    if dancing and i % 2 == 0: put(tone(75, .2, 18), i * .4, .3)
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
    marks = [1.8] + [x for s, d, _ in scenes[1:-1] for x in ([s + .4, s + d - .4] if d in (3.4, 4.2, 4.8, 6.0) else [s + 2, s + d - 1])] + [clock - 1]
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
