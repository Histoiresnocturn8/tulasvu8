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

## dossier-4
Village au bord d'un lac, nouveau défi « Le reflet ment » (comparer le village et son reflet) : un voilier qui part dans l'autre sens, un oiseau en moins, une horloge à une autre heure, une fenêtre qui ne s'allume que dans l'eau.

- `dossier-4.mp4` : vidéo finale. `miniature.jpg` : miniature.
- `sources/scene.html` : décor 3D et reflet (three.js). `shots.js` : rendu des images. `montage.py` : son et montage. `voix.mp3` : voix Hugo.

Refaire (environ 6 min ; Node, Chromium, ffmpeg, Python avec Pillow et numpy, police Inter Display) :
```
cd dossier-4/sources
npm install && node shots.js
python3 montage.py            # --preview pour une planche de contrôle
mv video.mp4 ../dossier-4.mp4 && python3 miniature.py
```
