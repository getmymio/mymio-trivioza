# Trivioza

Trivioza is a local Twitch chat game show for Mymio Live. It has seven original quiz formats, five broadcast looks, guided or automatic pacing, and an OBS overlay. The question bank and scores stay in a dedicated local SQLite database.

## Install and run

If Trivioza is missing from **Settings → Extensions**, download [the Trivioza-compatible Mymio bundle](https://github.com/getmymio/mymio-trivioza/releases/latest/download/mymio-trivioza-host.zip), extract it into its own folder, and run `setup.bat` on Windows or `setup.command` on macOS. Quit a running Mymio instance before starting setup. If Trivioza is already listed, keep using that installation.

1. Open **Add-ons** in Mymio Live, or **Settings → Extensions** in a compatible bundle. Install **Trivioza** and select **Open**.
2. Select **Test in browser** beside **Start show**. A private round uses your selected format, language, style, and answer time. It advances automatically with a practice viewer. Use **Pause** or **Next phase** to inspect a step.
3. Pick a language and format in **Show settings**. Use **Guided** to control each live phase or **Autopilot** to advance on a timer. **Show countdown on stage** controls timer visibility in the preview and OBS. The answer limit still applies. Connect Twitch through **Streamer → Connections** when you want to receive viewer answers.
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

Price Check works offline with branded products and named shops for the selected market. Players see the product and shop while they guess. The reveal shows the recorded price and date, with a shop link in the control page when available. **Refresh price references** optionally adds recent grocery observations from [Open Prices](https://openfoodfacts.github.io/open-prices/guides/data/). The bundled listings and previously downloaded observations remain available offline. Twitch is needed for real viewer answers. [Question and product data sources](data/README.md)

## Development

Run `python scripts/package.py` to create `dist/trivioza.zip`. To reproduce the companion host archive, run `python scripts/package_host.py <clean Mymio checkout>` against the public revision pinned in that script. GitHub Actions builds both files from stable version tags. The backend uses Python 3.11 and SQLite. The browser assets use HTML, CSS, SVG and JavaScript.
