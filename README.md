# Trivioza

Trivioza is a local Twitch chat game show for Mymio Live. It has seven original quiz formats, five broadcast looks, guided or automatic pacing, and an OBS overlay. The question bank and scores stay in a dedicated local SQLite database.

## Install and run

If Trivioza is missing from **Settings → Extensions**, download [the Trivioza-compatible Mymio bundle](https://github.com/getmymio/mymio-trivioza/releases/latest/download/mymio-trivioza-host.zip), extract it into its own folder, and run `setup.bat` on Windows or `setup.command` on macOS. Quit a running Mymio instance before starting setup. If Trivioza is already listed, keep using that installation.

1. Open **Mymio Live → Settings → Extensions**. Install **Trivioza** and select **Open**.
2. Connect Twitch through **Streamer → Connections**. Trivioza uses the connected channel's chat feed for answers. Try a test answer in the current game before starting your broadcast.
3. Pick a language and format. Use **Guided** to control each phase or **Autopilot** to advance on a timer.
4. Copy the OBS URL shown in Trivioza. In OBS create a **Browser Source**, paste the URL, and set the width and height to the chosen resolution. Enable its audio if you want the synthesized cues.

The overlay is served at `/trivioza` on the same Mymio Heart address, for example `http://127.0.0.1:8765/trivioza/`. Use the address shown in Mymio.

### Custom OBS address

If you control `mymio.live`, point that DNS name at your proxy and set `MYMIO_TRIVIOZA_OVERLAY_ORIGIN=https://mymio.live` in the environment that launches Heart. Restart Mymio. Here's a Caddy example for the same computer. It proxies the overlay and its WebSocket, with the controls still accessed through the local Mymio address. [Caddy reverse proxy documentation](https://caddyserver.com/docs/caddyfile/directives/reverse_proxy)

```caddyfile
mymio.live {
    @broadcast {
        method GET HEAD
        path /trivioza /trivioza/*
    }
    handle @broadcast {
        reverse_proxy 127.0.0.1:8765 {
            header_up Host 127.0.0.1:8765
        }
    }
    handle {
        respond 404
    }
}
```

The quiz and offline reference-price catalog work locally. Twitch is needed for real viewer answers. In Price Check, **Refresh price references** optionally caches public observations and marketplace references. Scryfall and Pokémon TCG API figures are converted using ECB rates through Frankfurter when available. DummyJSON entries are labelled as demonstration prices. If a source is unavailable, its previous cache and the offline catalog remain usable. Regional TV titles are provided for reference. [Question and product data sources](data/README.md)

## Development

Run `python scripts/package.py` to create `dist/trivioza.zip`. To reproduce the companion host archive, run `python scripts/package_host.py <clean Mymio checkout>` against the public revision pinned in that script. GitHub Actions builds both files from stable version tags. The backend uses Python 3.11 and SQLite. The browser assets use HTML, CSS, SVG and JavaScript.
