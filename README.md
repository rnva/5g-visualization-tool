# 5G network in 3D

An interactive model of a 5G network. It zooms from a city street, through the base station and the fibre, into the 5G core and down to the four rules inside the UPF. The phone, the base station and the server halls open up as you come closer. It is made for beginners and experts who know basic computer science.

![The city, the core building and the internet](docs/city.jpg)

## What you can do

- **Zoom** by scrolling, pinching, clicking a part or using the buttons. The trail at the top shows where you are, and Esc goes one level up.
- **Open 50 places**: the phone with its SIM, modem, antennas and five protocol layers, the base station with its antenna panel, RU, DU and CU, three server halls, every function in the core and each packet rule in the UPF.
- **Watch one mechanism at a time** in twelve moving close-ups: SIM keys, radio tiles, the identity check, the challenge, a policy rule, finding a function, slices, a service call, the tunnel wrapper, delay budgets, a local exit and session anchors. Seven have a control, such as "SMF 1 goes silent".
- **Play six sequences** step by step: registration, authentication, session setup, a packet's journey, paging and handover.
- **Search** parts and terms, such as TEID, PFCP or QoS flow. Press `/` to start.
- **Switch on Expert** for message names, protocols and 3GPP clause numbers.

Orange is user data and violet is signalling, everywhere.

## Run it

The page is plain files and needs no build step:

```sh
python3 -m http.server --directory site
```

Then open http://localhost:8000. It needs a browser with WebGL 2. Without it, a flat version with the same places and sequences appears. Add `#flat` to the address to see it.

## What is where

| Folder | Contents |
| --- | --- |
| `site/` | The page. `places.js` holds the places and glossary, `sequences.js` the six sequences, `app.js` the 3D view, `flat.js` the version without 3D. The two `*-model.js` files and `three-bundle.js` are generated. |
| `blender/` | The Blender scenes and the Python scripts that build them. |
| `tools/` | Scripts that turn the scenes into page files, and the tests. |
| `docs/` | Pictures rendered in Blender. |

To change a text, edit `places.js` or `sequences.js` and reload.

## Rebuild the models

The scripts are the source of the scenes: running them replaces the `.blend` files, so make lasting changes in the scripts. You need Node.js and Python with the `bpy` package (made with Blender 5.3).

```sh
cd tools
npm install
PYTHON=/path/to/python-with-bpy npm run build
npm run check        # clicks through the page in Chrome
npm run shots        # screenshots into tools/build
```

To render a picture: `python blender/city.py city,street,core 100 48 final` (cameras, size in percent, samples, file name).

## Accuracy

The model is not to scale. The phone and antenna panel are typical layouts, based on published teardowns and base station patents, not a real product. Round-trip times to the server halls are Ericsson's figures. Explanations are simplified. Clause numbers refer to 3GPP specifications and were read on sites that republish them, so check the official text before quoting it. Except for session setup, the message names in the sequences have not been checked against the 3GPP text.
