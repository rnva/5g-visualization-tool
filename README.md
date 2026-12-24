# 5G network in 3D

An interactive model of a 5G network. It zooms from a city street, through the base station and the fibre, into the 5G core and down to the four rules inside the UPF. The phone, the base station and the server halls open up as you come closer. It is made for beginners and experts who know basic computer science.

![The core hall: signalling machines on the upper floor, the UPF's two packet lanes below](docs/core.jpg)

![The city, the core building and the internet](docs/city.jpg)

| Security layer | Coverage map |
| --- | --- |
| ![The network at night, with protected links in teal](docs/security.jpg) | ![Three rings around one mast on a map to scale](docs/coverage.jpg) |

## What you can do

- **Zoom** by scrolling, pinching, clicking a part or using the buttons. The trail at the top shows where you are, and Esc goes one level up.
- **Open 50 places**: the phone with its SIM, modem, antennas and the five steps that turn a packet into radio, the base station with its antenna panel, RU, DU and CU, three server halls, every function in the core and each packet rule in the UPF.
- **See the core at work**: a dim hall with the control functions upstairs and the UPF's two packet lanes downstairs. One phone's story plays there, a message at a time, and a "Right now" line says what you are watching.
- **Watch one mechanism at a time** in seventeen moving close-ups: the five packet steps in the phone, SIM keys, radio tiles, the identity check, the challenge, a policy rule, finding a function, slices, a service call, the tunnel wrapper, delay budgets, a local exit and session anchors. Twelve have a control, such as "SMF 1 goes silent".
- **Play six sequences** step by step: registration, authentication, session setup, a packet's journey, paging and handover.
- **Take the tour**: ten steps that follow one tap on play, from the phone waking up to the phone resting again. It plays by itself, with pause, back and next.
- **Switch layers**: signalling or user data alone, *Security* (which keys protect which link) and *Coverage map* (how far 700 MHz, 3.5 GHz and 28 GHz reach, on a separate map that is to scale).
- **Search** parts and terms, such as TEID, PFCP or QoS flow. Press `/` to start.
- **Click an acronym**, such as AMF or RLC, to see what it stands for. Dotted lines mark them.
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
| `site/` | The page. `places.js` holds the places and glossary, `hall.js` the map of the core and the story that plays there, `sequences.js` the six sequences, `acronyms.js` what each acronym stands for, `closeups.js` what moves in each close-up, `packet.js` the board that shows a packet changing in the phone, `layers.js` the layers, `tour.js` the tour, `app.js` the 3D view, `flat.js` the version without 3D. The two `*-model.js` files and `three-bundle.js` are generated. |
| `blender/` | The Blender scenes and the Python scripts that build them. |
| `tools/` | Scripts that turn the scenes into page files, and the tests. |
| `docs/` | Pictures rendered in Blender, and screenshots of the page. |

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

To render a picture of the hall: `python blender/hall.py 1600 900 128 hall.png` (width, height, samples, file).

## Accuracy

The core hall is a picture of software. Each machine stands for a function that normally runs as many copies on ordinary servers. The numbers on the two lanes show an order that fits the standard's description of what a UPF does, and real products may combine steps. The story in the hall is shortened.

The city model is not to scale; the coverage map is. Its ranges and speeds are calculated estimates, and the assumptions are shown beside them. IPsec on N2, N3 and N4 is something 3GPP requires equipment to support, while the operator decides whether to use it. The phone and antenna panel are typical layouts, based on published teardowns and base station patents, not a real product. Round-trip times to the server halls are Ericsson's figures. Explanations are simplified. Clause numbers refer to 3GPP specifications and were read on sites that republish them, so check the official text before quoting it. Except for session setup, the message names in the sequences have not been checked against the 3GPP text.
