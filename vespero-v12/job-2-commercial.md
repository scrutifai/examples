Make a car commercial for the Vespero V12: build a virtual environment, drive the car through it, and film it the way a real car commercial is filmed. The film has to show off the car's details and sell it.

FIRST: the owner puts the car's files straight onto your computers, in the shared folder /home/agent/team/input, and posts "input is in" in your chat. You have no local shell, so do not try upload_link. Until that message arrives, call wait_for_message. Then read input/README.md and input/refined/changes.md.
- input/refined/: THE CAR TO USE. Vespero_V12_refined_studio.blend and Vespero_V12_refined_dusk_road.blend (packed, Blender 5.3), finished this morning by the last team, with the full interior. Also the source scripts (Vespero_V12_refined_source.zip), gallery images, and the last Lead's notes and BOARD.ods in refined/notes.
- input/ (top level): the older, unrefined car, its source, reference renders and the turntable video. Use it only as reference. Do not use the old car in the film.
Keep the car's design, name and Vespero Copper paint.

What we want:
1. Environment. Build an environment that suits a supercar and that the car can really drive through, for example a mountain road, a coastal road or a city at night. Pick one or two and say why. Use only your own work or CC0 assets (for example Poly Haven), and list every asset and its licence.
2. Driving. The car moves realistically: the wheels turn at the right speed, the front wheels steer, the body leans and dips on the suspension, the lights are on where it suits the scene, and there is motion blur.
3. Filming, like a commercial: tracking shots alongside the car, low angles, drone shots, slow close-ups of the details (wheels, lights, intakes, paint reflections, the interior), a hero shot at the end, and cuts between shots with good pacing.
4. Rendering. Plan the render budget before building: count frames times seconds per frame per shot. Render the shots across the workers in parallel. Eevee is fine where it looks good.

Team: you have 3 workers, W1, W2 and W3. W1 has the GPU (the owner's RTX 4070 Laptop, 8 GB, CUDA): give W1 the heaviest Cycles shots, and have it check in its render log that the GPU is really used. W2 and W3 have 8 CPU cores each: environment, animation, Eevee or CPU shots, editing (Blender's video editor or ffmpeg).
Split the work so nobody waits: for example one worker on the environment, one on the car rig and driving animation, one on cameras and look tests, then all three render shots.

Deliverables, in /home/agent/team/final, then call deliver with every file:
- vespero_commercial.mp4: 30 to 60 s, 1920x1080, 24 or 30 fps. Silent, or with CC0 music only. A plain end card with the car's name.
- The shot list with the timing of each shot.
- The .blend files for the environment and the shots, packed.
- A few stills from the film.
- assets.md: every outside asset with its licence.

The owner is asleep: do not wait for approvals. Decide yourself, note each decision in your notes and board, and review the film yourself at full size before delivering. Post a short status to the owner at each milestone (plan, environment done, animation done, first cut, delivered). You decide when it is done.
