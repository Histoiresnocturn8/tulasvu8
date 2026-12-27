# Trouve l'anomalie

Vidéos TikTok verticales : quatre pièces, une anomalie par pièce, réponse montrée à chaque niveau.

## dossier-2
Cuisine (la bouilloire disparaît), bureau (le livre bleu devient orange), miroir (le reflet de la plante disparaît), salon la nuit (la porte s'ouvre lentement, puis deux yeux apparaissent).

- `dossier-2.mp4` : vidéo finale, 1080x1920, 30 i/s, voix comprise. `miniature.jpg` : miniature.
- `sources/voix.mp3` : la prise de voix (ElevenLabs, voix Hugo, eleven_v4).
- `sources/s1.py` à `s4.py`, `lib.py`, `go.py` : pièces 3D (Blender, module Python `bpy`).
- `sources/plan.py` : découpe de la voix, minutage, sous-titres. `film.py` : montage. `son.py` : musique, bruitages, mixage.

## Refaire la vidéo du dossier 2
Python 3.13, ffmpeg, police Inter Display.
```
cd dossier-2/sources
pip install bpy numpy pillow opencv-python-headless
mkdir r out && python go.py a        # rendu des images, environ 45 min sur 4 coeurs
python son.py && python film.py v 0 2256 video.mp4
ffmpeg -i video.mp4 -i mix.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart dossier-2.mp4
```

## dossier-3
Magasin de jouets, nouveau défi « Trouve l'intrus » (rien à mémoriser) : un lapin parmi les oursons, un robot à un seul œil, un canard qui dort, un pingouin qui danse à l'envers.

- `dossier-3.mp4` : vidéo finale (1 min 18). `miniature.jpg` : miniature.
- `sources/scene.html` : décor et jouets 3D (three.js), jour et nuit. `shots.js` : rendu des images. `montage.py` : son et montage. `voix.mp3` : voix Hugo.

Refaire (environ 3 min ; Node, Chromium, ffmpeg, Python avec Pillow et numpy, police Inter Display) :
```
cd dossier-3/sources
npm install && node shots.js
python3 montage.py            # --preview pour une planche de contrôle
mv video.mp4 ../dossier-3.mp4 && python3 miniature.py
```

Version difficile : `dossier-3-difficile.mp4`, `miniature-difficile.jpg` et `sources-difficile/` (mêmes commandes). 20 jouets par niveau : un ourson à qui il manque une oreille, un robot sans antenne, un canard qui regarde ailleurs, un pingouin en retard sur la danse. Pas d'indice aux niveaux 3 et 4.
