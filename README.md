# Santa — Noël 2026

Static [Hugo](https://gohugo.io/) site for the Girard-Davila family Christmas
gift list, served at:

https://www.girard-davila.net/xmas-2026/

The repository originally held a 2013 Express + Jade + Sequelize/MySQL app
(`noel2013`). It is now a static Hugo site: receivers and gifts live in
`data/friends.yaml`, and opening a gift is checked client-side in
`static/javascripts/main.js` (no backend).

## Local preview

```bash
hugo server
# open http://localhost:1313/xmas-2026/
```

Build only:

```bash
hugo --minify   # writes public/
```

## Editing receivers and gifts

Edit `data/friends.yaml`:

```yaml
friends:
  - id: muriel
    name: Muriel
    img: muriel.png          # file in static/images/friends/
    openingCode: 7451        # code the receiver enters to open gifts
    message: "Joyeux Noël Muriel !"
    gifts:
      - name: "Un livre"
        link: "https://example.com/book"
        img: "gift.png"      # file in static/images/
        wrap: "wrap-3.png"   # wrap-0.png … wrap-15.png
        isOpened: false
```

A receiver with an empty `gifts` list shows "Les cadeaux arrivent bientôt…".
Once a gift is added, the receiver sees the wrapped gift and a code form; the
correct code reveals the gift(s) and remembers the opened state in the
browser's `localStorage`.

The receiver list for 2026 lives in `data/friends.yaml`. Friend photos are in
`static/images/friends/`; missing photos currently use generated SVG initial
placeholders (`victor.svg`, `marin.svg`, etc.).

## Publishing / hosting

Hosting follows the same release-asset pattern as
`girard-davila.net/airbus-tracker`:

1. This repo builds the Hugo site and publishes `public/` as a rolling GitHub
   release asset (`xmas-2026-build.tar.gz`, release tag `xmas-build`) on
   `alx/girard-davila.net`.
2. `alx/girard-davila.net`'s `deploy.yml` downloads that asset and extracts it
   to `public/xmas-2026/` before deploying GitHub Pages.

Publish a new build and trigger the live deploy:

```bash
./scripts/publish_release.sh
```

Use `NO_DEPLOY=1 ./scripts/publish_release.sh` to upload the asset without
dispatching the deploy. The GitHub Actions workflow in this repo
(`.github/workflows/build.yml`) builds the site on pushes and pull requests to
catch Hugo errors.
