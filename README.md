# Trivioza

Trivioza is a local Twitch chat game show for Mymio Live. It has seven original quiz formats, five broadcast looks, guided or automatic pacing, and an OBS overlay. The question bank and scores stay in a dedicated local SQLite database.

## Install and run

1. Open **Mymio Live → Settings → Extensions**. Install **Trivioza** and select **Open**. This needs a Mymio build with Trivioza support.
2. Connect Twitch through **Streamer → Connections**. Trivioza uses the connected channel's chat feed for answers. You can also try a private round with the simulator.
3. Pick a language and format. Use **Guided** to control each phase or **Autopilot** to advance on a timer.
4. Copy the OBS URL shown in Trivioza. In OBS create a **Browser Source**, paste the URL, and set the width and height to the chosen resolution. Enable its audio if you want the synthesized cues.

The overlay is served at `/trivioza` on the same Mymio Heart address, for example `http://mymio.localhost:8765/trivioza/`. Use the address shown in Mymio. `https://mymio.live/trivioza` requires a hostname and HTTPS reverse proxy you control that routes the overlay and its WebSocket to your Heart installation. GitHub hosts the source and packages.

The quiz and offline reference-price catalog work locally. Twitch is needed for real viewer answers. In Price Check, **Refresh price references** optionally caches public observations and marketplace references. Scryfall and Pokémon TCG API figures are converted using ECB rates through Frankfurter when available. DummyJSON entries are labelled as demonstration prices. If a source is unavailable, its previous cache and the offline catalog remain usable. Regional TV titles are provided for reference. [Question and product data sources](data/README.md)

## Development

Run `python scripts/package.py` to create `dist/trivioza.zip`. GitHub Actions packages stable version tags for the Extensions manager. The backend uses Python 3.11 and SQLite. The browser assets use HTML, CSS, SVG and JavaScript.
