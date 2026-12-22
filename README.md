# Umentality · Watertoren Vlaardingen

Versie 5 van de Nederlandstalige website met de 3D-animatie van de Watertoren, twee abseilers en de sportbeelden van Umentality.

## Lokaal bekijken

Voer vanuit de hoofdmap van de repository het volgende commando uit.

```sh
python -m http.server 8000 --directory dist
```

Open [localhost:8000](http://localhost:8000).

## Hosting

Gebruik `dist` als publicatiemap voor statische hosting. De website is direct klaar voor gebruik en heeft geen installatie of buildstap nodig. De startpagina is `dist/index.html`. Behoud de bestandsnamen en de onderlinge paden in deze map.

## Animatie en montage

- `dist/hero` is de openingsvideo van 18 seconden.
- `dist/watertoren` bevat de doorlopende 3D-animatie van 18 seconden.
- `dist/umentality-film` is de montage van 30 seconden met muziek.

Elke video is beschikbaar als MP4 en WebM. Het 3D-model en de beweging van de sporters staan in `design/render.py` en `design/rappel.py`. Zie de [montage-instructies](design/film/README.md) voor de bronfilms en het renderproces.
