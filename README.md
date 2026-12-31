# Lumnek Bay: interactive 3D resort tour

A concept website for a **fictional** beachfront resort in La Union, Philippines. The building, units, rates and availability are invented, and nothing is sent from the booking button.

![Lumnek Bay tower at sunset](public/media/ring/00.jpg)

## What it does

- Turn the building through 36 rendered angles and click a floor
- See a furnished cutaway of the floor and pick a unit
- Look around four rooms in 360 degrees, with info points
- Watch the arrival court and the beach as seamless loops
- Works with mouse, touch and arrow keys, and respects reduced motion

## How it is made

The scenes are modelled in Python and rendered in Blender (Cycles). The site is React, TypeScript, Vite and Three.js. Floor outlines are drawn by repeating the Blender camera in `src/project.ts`.

## Run it

```bash
npm install
npm run dev
```

## Render it again

`blender/` holds the scene scripts. `fetch.py` downloads the textures and sky from [Poly Haven](https://polyhaven.com) (CC0), and `scripts/media.sh` copies finished renders into `public/media`.

Built by [Godwin John G. Taningco](https://godwintaningco.vercel.app).
