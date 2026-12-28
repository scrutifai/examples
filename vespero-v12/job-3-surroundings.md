Make the Vespero V12 commercial look like a real, filmed car commercial. Keep the car, the shots and the cut. Make all the surroundings hyper-realistic and re-render the whole film, so the quality is clearly higher than the delivered version.

FIRST, BEFORE ANYTHING ELSE
1. Propose your two workers at once with propose_workers: W1 and W2, both on claude-opus-5-5. W1 is the GPU worker (gpu: true). W2 is a CPU worker. They are started as soon as the proposal fits this layout.
2. The owner puts the files straight onto your computer, in the shared folder /home/agent/team/input, and posts "input is in" in your chat. You have no local shell, so do not try upload_link. Until that message arrives, call wait_for_message. Then read input/commercial/README.md, input/commercial/shot_list.md, input/commercial/assets.md and input/commercial/source/README.md.

INPUT (/home/agent/team/input)
- commercial/: the delivered film. vespero_commercial.mp4 (43.0 s, 1920x1080, 24 fps, with sound) and the silent cut, vespero_film.blend (film v6, packed, Blender 5.3: environment, rigged car, 13 cameras on timeline markers, shot k = frames 1000k+1 onward), vespero_environment.blend, stills/, shot_list.md, assets.md, and source/ with every script that built the environment, rig, animation, cameras, film file, renders, sound and edit. The README lists the known faults of the delivered cut (mixed builds, see-through intake in S05, pale far ridges, floating grass).
- car/: the refined car (Vespero_V12_refined_*.blend), its source and changes.md. The car in vespero_film.blend is this car.

WHAT WE WANT
1. Hyper-realistic surroundings. The alpine pass at golden hour stays, but everything around the car must look photographed: the road (real asphalt with wear, patches, tar seams, painted lines with chips, kerbs, drains, gravel at the edges), the terrain (rock faces with real geology, scree, soil, alpine grass and flowers at believable density and scale, no repeating patterns), trees and vegetation, crash barriers, posts, signs, walls, the avalanche gallery's concrete, the summit viewpoint, the far mountains (real scale and aerial perspective, no ghosts), the sky and clouds, the sun and light (a real HDRI or physical sky matched to the time of day), atmosphere and haze, dust. Replace or rebuild every surrounding asset that looks like CG. Judge each shot against real photographs of alpine passes at golden hour and say what you compared it to.
2. Keep: the car's design, name and Vespero Copper paint, the driving animation, the 13 shots, their cameras, timing and order, the edit and the end card. You may fix the car only where the surroundings show a fault in it (contact, reflections). Fix every known fault in the README.
3. Re-render the whole film from one build, at a higher quality than before (the delivered film used 24 to 48 samples): more samples with denoising, real motion blur, correct colour management (AgX or Filmic, an even grade across shots). Add film-like camera touches where a real crew would have them (slight lens distortion and vignette, subtle chromatic aberration, natural depth of field on the close-ups), never so much that the car looks soft.
4. Sound: reuse the delivered sound design, re-synced to the new cut if any timing changes. Only own work or CC0.
5. Assets: only your own work or CC0 assets (for example Poly Haven or ambientCG). List every asset and its licence in assets.md. No other car maker's name, logo or car anywhere in the film, and no real brand on signs.

TEAM
- Lead (you): 8 CPU cores. Plan, split the shots, set the look, review every shot at full size, edit and deliver. Keep your own computer light.
- W1: the owner's RTX 4070 Laptop GPU (8 GB, CUDA/OptiX) plus 8 cores. Models and renders. It runs the Cycles render queue on the GPU. Watch the 8 GB: check in the render log that the GPU is really used and that scenes fit (simplify far geometry, use instancing, texture limits).
- W2: 24 CPU cores and the most memory. Models and renders too: heavy terrain, scattering, geometry nodes, texture work, simulations, and CPU Cycles renders in parallel with the GPU.
Both workers do modeling and rendering. Split the work so nobody waits: for example W2 builds the terrain, rock and vegetation while W1 builds the road, gallery and props and runs look tests, then both render shots.
Plan the render budget before building: frames times seconds per frame per shot, on each machine, and say when the full film will be done.

DELIVERABLES, in /home/agent/team/final, then call deliver with every file:
- vespero_commercial_v2.mp4: the same cut, 1920x1080, 24 fps, H.264, with the sound. Also vespero_commercial_v2_silent.mp4.
- before_after/: for each shot, one frame of the old film next to the same frame of the new one.
- stills/: about 10 frames from the new film, 1920x1080 PNG.
- vespero_film_v2.blend and vespero_environment_v2.blend, packed.
- shot_list.md, assets.md, and changes.md (what changed in the surroundings, shot by shot).

RULES
- Do not wait for approvals. Decide yourself, write each decision in your notes and board, and post a short status to the owner at each milestone: plan, surroundings look test, surroundings done, first full render, delivered.
- Keep all work in /home/agent/team and keep backups of the .blend files as you go.
- Review the final film yourself at full size before delivering. You decide when it is done.
