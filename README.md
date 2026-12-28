# Trouve l'anomalie

Vidéos TikTok verticales : quatre pièces, une anomalie par pièce, réponse montrée à chaque niveau.

## dossier-2
Cuisine (la bouilloire disparaît), bureau (le livre bleu devient orange), miroir (le reflet de la plante disparaît), salon la nuit (la porte s'ouvre lentement, puis deux yeux apparaissent).

- `dossier-2.mp4` : vidéo finale, 1080x1920, 30 i/s, voix comprise. `miniature.jpg` : miniature.
- `sources/voix.mp3` : la prise de voix (ElevenLabs, voix Hugo, eleven_v4).
- `sources/s1.py` à `s4.py`, `lib.py`, `go.py` : pièces 3D (Blender, module Python `bpy`).
- `sources/plan.py` : découpe de la voix, minutage, sous-titres. `film.py` : montage. `son.py` : musique, bruitages, mixage.

## Refaire la vidéo
Python 3.13, ffmpeg, police Inter Display.
```
cd dossier-2/sources
pip install bpy numpy pillow opencv-python-headless
mkdir r out && python go.py a        # rendu des images, environ 45 min sur 4 coeurs
python son.py && python film.py v 0 2256 video.mp4
ffmpeg -i video.mp4 -i mix.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart dossier-2.mp4
```

## dossier-5 et dossier-6
Dossier 5, la fête foraine : un jeu différent par niveau (gobelets, ombres, ballons à compter, passager remplacé). Dossier 6, la pâtisserie : « Trouve le coupable ».
Il faut Node, Chromium, Python (numpy, pillow) et ffmpeg. Dans `sources/` : `npm install`, `node shots.js` (images), `python3 miniature.py`, `python3 montage.py` (écrit `video.mp4`).
