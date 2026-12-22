# Umentality in beeld

De openingsvideo loopt na 18 seconden door. De langere film duurt 30 seconden. Beide gebruiken beeld uit de aftermovies van [SPORTterras](https://umentality.nl/sportterras) en [sHARINGtheSWIMming](https://umentality.nl/sharingtheswimming). De muziek is gemaakt met score.py. De videobestanden in dist zijn klaar voor gebruik.

## Montage opnieuw renderen

Werk vanuit de hoofdmap met FFmpeg, Python, NumPy, OpenCV, ModernGL met EGL, SciPy, Pillow, FontTools en Brotli. Gebruik een lege tijdelijke werkmap onder /tmp/real en een map /tmp/w. Voer de volgende opdrachten uit op een ontwikkelmachine. De bronfilms worden alleen bij het renderen gebruikt. Er vindt geen verbinding met de bronsite plaats bij het afspelen.

```bash
mkdir -p /tmp/real
curl -fLsS https://umentality.nl/files/sportterras-2026-after-movie-versie-4.mp4 -o /tmp/real/sportterras.mp4
curl -fLsS https://umentality.nl/files/vs21-aftermovie.mp4 -o /tmp/real/vs21-aftermovie.mp4
python design/toren/render.py
ffmpeg -y -i /tmp/tower-hq.mp4 -pix_fmt yuv420p -vcodec libx264 -preset medium -threads 5 -crf 17 -maxrate 9000k -bufsize 13000k -movflags +faststart -an dist/watertoren.mp4
python - <<'PY'
from fontTools.ttLib import TTFont
for target,src in (('anton','anton'),('font4','manrope'),('font7','strong')):
    font=TTFont('dist/'+src+'.woff2')
    font.flavor=None
    font.save('/tmp/'+target+'.ttf')
PY
python design/film/score.py
python design/film/cut.py hero
python design/film/cut.py film
ffmpeg -y -i dist/umentality-film.mp4 -ss 0.6 -frames:v 1 -quality 96 dist/film.webp
ffmpeg -y -ss 45.36 -i /tmp/real/vs21-aftermovie.mp4 -frames:v 1 -quality 96 dist/water.webp
for file in hero watertoren umentality-film
do
  ffmpeg -y -i "dist/$file.mp4" -c:a libopus -b:a 160k -c:v libvpx-vp9 -b:v 4900k -maxrate 6200k -bufsize 7500k -crf 22 -row-mt 1 -threads 5 -speed 4 -tile-columns 2 "dist/$file.webm"
done
```

Voeg proof toe achter hero of film om een contactvel te maken. De film gebruikt de originele video van SPORTterras op 3840 × 2160 en de zwemfilm op 1920 × 1080. De titels worden op de uitvoerresolutie getekend.

## De Watertoren

De gevel is de echte gevel: een foto van de toren, geprojecteerd op een 3D-model met dezelfde maten. Zet die foto als `/tmp/w/foto1.png` klaar (694 x 1041 pixels; hij staat vanwege de rechten van de fotograaf niet in deze repository) en voer uit vanuit `design/toren`:

- `foto.py` berekent waar de fotograaf stond en hoe de toren is ingedeeld.
- `steen.py` haalt een recht stuk metselwerk uit de foto.
- `bake.py bak 32` rekent het licht uit voor de uitbouw, de dakrand en het hek (`pip install bpy`).

Voer daarna vanuit de hoofdmap `design/toren/render.py` uit voor de 432 beelden. Met `montage.py` vervang je alleen de torenbeelden in een bestaande `hero.mp4` of `umentality-film.mp4`; de bronfilms zijn dan niet nodig. `oud-model.py` is de vorige versie.
