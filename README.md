# MOTO-HUB modules

Loadable modules for MOTO-HUB, the community dashboards, and the lists the app reads to find them.

Browse the dashboards in the **[gallery on motohub.techub.eu](https://motohub.techub.eu/dashboards.html)** ·
the app: **[MOTO-HUB ADV-SOLO](https://github.com/vincenzobpt/MOTO-HUB-ADV-SOLO-releases)** ·
help and sharing: **[Discord](https://discord.gg/FzhXZtPhC8)** ·
follow the page: **[Facebook](https://www.facebook.com/motohub.techub.eu/)**

MOTO-HUB ships knowing how to run a projection on a motorcycle's dashboard — the compositor, the
encoder, the transport — but not what to project. A module supplies that, and arrives with its own
screens and its own name: an app with nothing installed here has nothing to offer and says so.

## What is in this repository

- **`index.json`** — what the app fetches to know what exists. Adding a module to the offer is
  publishing a file here, not shipping an app update.
- **Releases** — one `.mhm` package per module version, attached as a release asset.
- **`dashboards/`** — the community dashboards: the `.mhd` files, and the index the app's
  Community page reads. See [Community dashboards](#community-dashboards).

Nothing else. The modules' source lives in their own repositories, under their own licences.

## The `.mhm` package

One file: a zip holding the module's dex and the Ed25519 signature that covers it. One file
rather than two because two that only make sense together are two chances to pair the wrong ones.

The app verifies that signature when the module is installed **and again every time it is
loaded** — a file that passed on the way in can still be replaced afterwards, and nothing else
checks it. The platform vets the signer of an APK; a file the app loads itself has no such gate.
So a package downloaded from here and one picked out of Downloads meet exactly the same checks:
where a file came from changes nothing about how far it is trusted.

Assets are named `<module-id>-<version>.mhm`. The version must start with a digit, which is what
stops `android-auto` from claiming `android-auto-extras-1.0.0.mhm` once modules multiply.

## Adding a module to the list

Append an object to `index.json`:

```json
{
  "id": "android-auto",
  "displayName": "Android Auto",
  "summary": "Runs Android Auto on the motorcycle's screen.",
  "owner": "vincenzobpt",
  "repository": "MOTO-HUB-modules"
}
```

`owner`/`repository` say where the releases are; a module hosted elsewhere points there instead.

Four optional fields put the module on the app's Ride page, in a banner shown only to riders who
do not have it yet (ADV-SOLO 0.1.32 or newer; older apps ignore them):

- `tagline` — the line under the name; `summary` when absent.
- `image` — a 16:10 picture (1280×800 WebP works well), as a path in this repository or an
  `https://` URL. Keep the bottom third quiet: the name and the tagline are written over it.
- `accent` — the module's colour, `#RRGGBB`.
- `contractVersion` — the contract the published package needs; an app that speaks less does not
  advertise it.

The index only advertises. Nothing in it is trusted: the app still verifies whatever it downloads
against its own key, and refuses a package whose manifest says something different from what the
index promised.

## Modules

| Module | Licence | Source |
| --- | --- | --- |
| `android-auto` | AGPL-3.0-only | [MOTO-HUB-module-sdk](https://github.com/vincenzobpt/MOTO-HUB-module-sdk/tree/main/modules/android-auto), tagged `android-auto-<version>` for every release |
| `motohub-flyby` | Proprietary | Closed source |
| `flyby-route-simulator` | AGPL-3.0-only | [MOTO-HUB-module-sdk](https://github.com/vincenzobpt/MOTO-HUB-module-sdk/tree/main/modules/flyby-route-simulator), tagged `flyby-route-simulator-<version>` |
| `dashcam` | AGPL-3.0-only | [MOTO-HUB-module-sdk](https://github.com/vincenzobpt/MOTO-HUB-module-sdk/tree/main/modules/dashcam), tagged `dashcam-<version>` |
| `dash` | Proprietary | Closed source |

Want to write a module of your own? The **[MOTO-HUB module SDK](https://github.com/vincenzobpt/MOTO-HUB-module-sdk)** has the module API (Apache-2.0),
the Gradle plugin that packages and signs a `.mhm`, an example module and the documentation.

## Community dashboards

The dashboards riders share, shown in the app under **Ride → Dashboards → Community**, and on the web
in the **[dashboard gallery](https://motohub.techub.eu/dashboards.html)**.

<p align="center">
<img src="dashboards/previews/moto-hub-studio.pov-visor.png" alt="Visor: a 3D rider's-eye view with speed, trip and altitude" width="32%">
<img src="dashboards/previews/moto-hub-studio.player-one.png" alt="Player One: an 8-bit game over a 3D view of the road" width="32%">
<img src="dashboards/previews/moto-hub-studio.aa-sunset-drive.png" alt="AA Sunset Drive: a synthwave sunset speedometer beside the Android Auto area" width="32%">
<br>
<img src="dashboards/previews/moto-hub-studio.pov-skywriter.png" alt="Skywriter: the speed written in the sky above the road, gear and revs in the corners" width="32%">
<img src="dashboards/previews/moto-hub-studio.aa-comic.png" alt="AA Comic: comic-book panels for speed, gear and revs around the Android Auto area" width="32%">
<img src="dashboards/previews/moto-hub-studio.wow-3d-ride.png" alt="WOW 3D Ride: speed and gear on one side, the next turn on the other, the road clear between" width="32%">
</p>

```
dashboards/
  files/<id>.mhd        the dashboards, one file each, named after the id inside
  listing.json          the only hand-written part: kind, tags, featured
  index.json            generated - never edit
  previews/<id>.png     generated - extracted from each file
```

### Adding a dashboard

The simple way: make it in **[MOTO-HUB Studio](https://motohub.techub.eu/studio-manual/)**, the desktop
editor ([free licence](https://motohub.techub.eu/studio/licence/)), and press **Share with the community** in Dash or in Dashboards. Studio
checks the file, gives it an id under your public nickname (`yournick.alpine-split`) and sends it
for review. Once it is approved it appears here and in the app; Studio shows where it stands under
**My submissions**.

By pull request, if you prefer:

1. Make it in MOTO-HUB Studio and save it as `.mhd`, with a preview image.
   Give it an id of your own (`yourname.alpine-split`): ids starting with `motohub.` belong to
   the dashboards the app ships.
2. Put the file in `dashboards/files/`, named `<id>.mhd`.
3. Optionally describe it in `dashboards/listing.json`:

   ```json
   {
     "yourname.alpine-split": { "kind": "touring", "tags": ["curves", "mountain"], "featured": false }
   }
   ```

   `kind` is one of `ride`, `touring`, `engine`, `track`, `minimal` (default `ride`).
4. Open a pull request. The workflow checks every file; once merged it rebuilds
   `dashboards/index.json` and the previews.

To check locally: `python3 tools/build_dashboard_index.py --check`.

### What the index says, and where it comes from

Everything the app filters on is read from the file itself, never typed by hand:

- **`layouts`** — every layout in the file, main canvas first and then each variant, with its
  size, its shape (`orientation`) and the screens it is offered to (`when`: `landscape`,
  `portrait` or `any`). "Fits my TFT" runs the same choice the phone makes when it draws, so a
  landscape dashboard with a portrait variant fits a portrait TFT. `canvas` (the main layout) and
  `orientations` stay for older app versions.
- **`requires.obd`** — only when the author declared `"requires": {"obd": true}`: the dashboard
  is meaningless without an ELM327 adapter.
- **`usesObd`** — the dashboard reads engine values (an OBD gauge, signal or condition). Those stay
  blank or hidden until an adapter is paired; the rest of the dashboard works without one.
- **`madeWith`** — `dash` when the file was made in MOTO-HUB Studio's Dash (it carries a
  `look.json`), `editor` when it was drawn element by element in Dashboards. Studio's Community
  page filters on it; apps that do not know the field ignore it.
- the map engine (the first map element decides; no map means the OBD session), a module it
  needs, the minimum app version, and the elements used.

```json
"canvas": { "width": 800, "height": 480 },
"layouts": [
  { "width": 800, "height": 480, "orientation": "landscape", "when": "landscape" },
  { "width": 480, "height": 800, "orientation": "portrait", "when": "portrait" }
],
"orientations": ["landscape", "portrait"],
"requires": { "obd": false, "module": null, "app": null },
"usesObd": true,
"madeWith": "editor"
```

Published and updated dates are the file's first and last commit. Each entry carries the
SHA-256 of the file and of its preview.

### Why it can be trusted as far as it needs to be

A dashboard carries no code: the worst a bad file can do is draw badly. The app fetches the index
and the files from this repository's raw host (no GitHub API, no token), checks each download
against the SHA-256 in the index, and then imports it through the same validator as a file picked
from the phone's storage - where a dashboard came from changes nothing about what it may do.

## Community

Questions, a module idea, or a dashboard to show off: the **[MOTO-HUB Discord](https://discord.gg/FzhXZtPhC8)**.
News and release notes for every MOTO-HUB app are on **[motohub.techub.eu](https://motohub.techub.eu)**.
