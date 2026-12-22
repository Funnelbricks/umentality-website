# Umentality · Watertoren Vlaardingen

Versie 5 van de Nederlandstalige website met de 3D-animatie van de Watertoren, twee abseilers en sportbeelden van Umentality.

## Lokaal bekijken

Gebruik Node.js 18 of hoger. Alleen het contactformulier gebruikt een npm-pakket (`nodemailer`), de site zelf bouwt zonder. Voer de volgende opdrachten uit vanuit de hoofdmap van de repository.

```sh
npm run build
python -m http.server 8000 --directory dist
```

Open [localhost:8000](http://localhost:8000).

## Hosting

Gebruik `npm run build` als buildopdracht en `dist` als publicatiemap. Voor Vercel zijn beide instellingen opgenomen in `vercel.json`. Voor een andere statische host kun je de inhoud van de gegenereerde map `dist` uploaden.

## Contactformulier

Het formulier verstuurt via `api/contact.js`, een functie op Vercel die mailt vanuit een eigen mailbox. Stel deze omgevingsvariabelen in bij het Vercel-project. Zet het wachtwoord nooit in de repository.

- `SMTP_HOST`, `SMTP_USER` en `SMTP_PASS`: de gegevens van de mailbox die verstuurt.
- `SMTP_PORT`: standaard `465`.
- `MAIL_FROM`: standaard gelijk aan `SMTP_USER`.
- `MAIL_TO`: standaard `info@umentality.nl`.

Zonder deze gegevens, of op een host zonder Vercel-functies, biedt het formulier aan om het bericht in de mailapp te openen.

## Projectstructuur

- `site/` bevat de website, foto's, lettertypen en kleinere videobestanden. Pas hier de website aan.
- `video-parts/` bevat de twee grotere video's in genummerde delen. De build voegt die zonder hercompressie samen en controleert elk bestand aan de hand van de SHA-256-controlesom in `videos.json`.
- `dist/` bevat na de build de complete website met alle video's in MP4 en WebM. Deze map wordt lokaal gegenereerd.
- `design/` bevat het [torenmodel](design/toren/model.py), de bewegingscode van de abseilers, de muziek en de [montage-instructies](design/film/README.md).

De hero en de afzonderlijke 3D-animatie duren elk 18 seconden. De montage met sportbeelden en muziek duurt 30 seconden.
