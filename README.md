# Umentality · Watertoren Vlaardingen

Versie 5 van de Nederlandstalige website met de 3D-animatie van de Watertoren, twee abseilers en sportbeelden van Umentality.

## Lokaal bekijken

Gebruik Node.js 18 of hoger. Er zijn geen externe npm-pakketten nodig. Voer de volgende opdrachten uit vanuit de hoofdmap van de repository.

```sh
npm run build
python -m http.server 8000 --directory dist
```

Open [localhost:8000](http://localhost:8000).

## Hosting

Gebruik `npm run build` als buildopdracht en `dist` als publicatiemap. Voor Vercel zijn beide instellingen opgenomen in `vercel.json`. Voor een andere statische host kun je de inhoud van de gegenereerde map `dist` uploaden.

## Projectstructuur

- `site/` bevat de website, foto's, lettertypen en kleinere videobestanden. Pas hier de website aan.
- `video-parts/` bevat vier grotere video's in genummerde delen. De build voegt die zonder hercompressie samen en controleert elk bestand aan de hand van de SHA-256-controlesom in `videos.json`.
- `dist/` bevat na de build de complete website met alle video's in MP4 en WebM. Deze map wordt lokaal gegenereerd.
- `design/` bevat het torenmodel, de bewegingscode van de abseilers, de muziek en de [montage-instructies](design/film/README.md).

De hero en de afzonderlijke 3D-animatie duren elk 18 seconden. De montage met sportbeelden en muziek duurt 30 seconden.
