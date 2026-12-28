# Car project SPEC (owned by Lead, read-only for workers)

Target: "Vespero V12", an ORIGINAL mid-engine supercar in the Italian wedge-supercar style
(very low, sharp wedge, low cabin, angular faceted surfaces, big side intakes, hexagon/Y-shaped
light and vent details). It must NOT be an exact copy of any real car model.
NO real logos, badges or brand names anywhere.
Tool: Blender 5.3 (`blender -b -P script.py`), Cycles CPU, effectively 8 cores and 3 GiB RAM (cgroup caps), no GPU. Use --factory-startup.

## Units and axes (everyone MUST follow)
- Meters. Ground plane Z = 0. Car centered on X = 0 (width along X, symmetric).
- Car faces -Y (front bumper at negative Y). Rear at +Y.
- Front axle center: (x=±0.860, y=-1.350, z=0.343). Front tire radius 0.343, width 0.255.
- Rear axle center:  (x=±0.850, y=+1.350, z=0.367). Rear tire radius 0.367, width 0.335.
- Overall: length 4.78 (y from -2.45 to +2.33), width 2.03 (body, without mirrors),
  height 1.106 (roof top, lowered 19:05 per review F4), ground clearance ~0.12.

## Files
- Each part: a Python build script + the .blend it makes, in /home/agent/team/parts/
  - body:   build_body.py   -> body.blend    (collection "Body")       W1
  - wheels: build_wheels.py -> wheels.blend  (collection "Wheels")     W2
  - details: build_details.py -> details.blend (collection "Details")  W2
  - scene:  build_scene.py, materials.blend, assemble_and_render.py    W3
- Everything in a part lives in ONE collection with the name above.
- Apply scale/rotation. Object names prefixed by part, e.g. "Body_Shell", "Wheel_FL".

## Material names (contract)
Parts assign placeholder materials with EXACTLY these names. W3's materials.blend holds the
final versions; assembly swaps by name.
  Paint, Paint_Black (roof/trim accents), Glass, Glass_Tinted, Chrome, Black_Plastic,
  Black_Gloss, Carbon, Rubber, Rim, Brake_Disc, Caliper, Head_Light_Lens, Head_Light_Emit,
  Tail_Light_Lens, Tail_Light_Emit, Grille_Mesh, Interior

## Progress
- Post status in #team when a milestone is done, with a preview PNG in /home/agent/team/renders/.
- Lead tracks the board at /home/agent/team/BOARD.ods. Do not edit it.

## Render budget (D5, 18:59)
- 8 effective CPU cores. Previews: 640x360 to 1280x720, 32-64 samples + OIDN denoise.
- Finals (Lead): 1920x1080, 128-192 samples + denoise, adaptive sampling on.
- Long jobs: setsid nohup blender -b ... > log 2>&1 < /dev/null & disown   (plain & dies with the command)
