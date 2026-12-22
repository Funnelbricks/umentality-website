# Umentality in beeld

De openingsvideo loopt na 18 seconden door. De langere film duurt 30 seconden. Beide gebruiken beeld uit de aftermovies van [SPORTterras](https://umentality.nl/sportterras) en [sHARINGtheSWIMming](https://umentality.nl/sharingtheswimming). De muziek is gemaakt met score.py. De videobestanden in site en video-parts zijn klaar voor gebruik.

## Welke video laadt waar

| Bestand | Beeld | Voor |
| --- | --- | --- |
| `hero-4k.mp4` | 2880 x 2160, AV1 | opening op computer en tablet |
| `hero.mp4` | 1920 x 1440, H.264 | opening in browsers zonder AV1, zoals Safari op oudere Macs |
| `hero-telefoon.mp4` | 1440 x 1080, H.264 | opening op de telefoon |
| `watertoren-4k.mp4`, `umentality-film-4k.mp4` | 3840 x 2160, AV1 | videovenster op grotere schermen |
| `watertoren.mp4`, `umentality-film.mp4` | 1920 x 1080, H.264 | videovenster op de telefoon en in browsers zonder AV1 |

De browser kiest zelf het bestand dat past. De opening is 4:3 en heeft daarom de hoogte van 4K, maar niet de volle breedte.

## Montage opnieuw maken met de bronfilms

Werk vanuit de hoofdmap met FFmpeg, Python, NumPy, OpenCV, Pillow, FontTools en Brotli. De bronfilms worden alleen bij het renderen gebruikt. Er vindt geen verbinding met de bronsite plaats bij het afspelen.

```bash
mkdir -p /tmp/real
curl -fLsS https://umentality.nl/files/sportterras-2026-after-movie-versie-4.mp4 -o /tmp/real/sportterras.mp4
curl -fLsS https://umentality.nl/files/vs21-aftermovie.mp4 -o /tmp/real/vs21-aftermovie.mp4
python - <<'PY'
from fontTools.ttLib import TTFont
for target,src in (('anton','anton'),('font4','manrope'),('font7','strong')):
    font=TTFont('site/'+src+'.woff2')
    font.flavor=None
    font.save('/tmp/'+target+'.ttf')
PY
python design/film/score.py
python design/toren/render.py
python design/film/cut.py hero 4k
python design/film/cut.py film 4k
```

Voeg proof toe achter hero of film om een contactvel te maken. De film gebruikt de originele video van SPORTterras op 3840 x 2160 en de zwemfilm op 1920 x 1080. De titels worden op de uitvoerresolutie getekend.

## De Watertoren in 4K

De toren op de site is de echte toren: twee foto's, geprojecteerd op een 3D-model met dezelfde maten. De beelden zijn 3840 x 2160 pixels. Nodig zijn Python met NumPy, OpenCV, SciPy, Shapely, ModernGL met EGL, PyTorch en Spandrel. Alles draait op de eigen computer.

De foto's staan vanwege de rechten van de fotografen niet in deze repository. Zet ze klaar in `/tmp/w/sr/in` als `foto1.png` (blauwe lucht, 694 x 1041) en `foto3.png` (met de uitbouw, 1200 x 983), en zet foto 1 ook in `/tmp/w/foto1.png`. Voer daarna uit vanuit `design/toren`:

1. `scherper.py` vergroot de foto's en `design/sky.jpg` vier keer en haalt de vervorming van de compressie eruit. De modellen `4xNomosWebPhoto_RealPLKSR` en `4xNomosWebPhoto_atd` zijn van Philip Hofmann (CC BY 4.0).
2. `foto.py` en `foto3.py` berekenen waar de fotografen stonden en hoe de toren en de uitbouw zijn ingedeeld.
3. `gevel.py` en `uitbouw.py` rollen de muren plat uit op 160 pixels per meter. Ramen, beton en kleur komen uit de foto; de bakstenen worden steen voor steen getekend, omdat ze op de foto te klein zijn.
4. `lucht.py` splitst de lucht in wolken en bomen.

Vanuit de hoofdmap tekent `design/toren/render.py` daarna de 432 beelden (ongeveer tien minuten). Met `montage.py` vervang je alleen de torenbeelden in een bestaande opening of film; de bronfilms zijn dan niet nodig. De sportbeelden worden daarbij vergroot en blijven dus zo scherp als het origineel. `oud-model.py` is het model van voor versie 6.
