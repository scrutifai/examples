Refine the Vespero V12 so every part of the car looks as detailed and refined as its wheels.

The car was built by our last team. Its files are on this PC in <folder on the PC>\input. Bring them into your computer with upload_link and put them in /home/agent/team/input so the workers can use them:
- Vespero_V12_studio.blend and Vespero_V12_dusk_road.blend: the finished scenes, studio and dusk road.
- parts/: body.blend, details.blend, wheels.blend, materials.blend and scene.blend, the parts the car is assembled from.
- source/: the Python scripts that build each part and scene (blender -b --factory-startup -P <script>), plus SPEC.md.
- reference/: the current final renders (studio and road, 6 camera angles each), the wheel close-up, and the details renders.
- notes/: the last Lead's notes and BOARD.ods with every decision. Read them first, because the design decisions still stand.

The goal: the wheels are the quality bar. Every other part (body shell, panels, lights, mirrors, spoiler, exhaust, intakes, glass, interior where visible, underside where visible) must reach the same level of detail and finish. There should be no roughness anywhere except where it is part of the design. Things to look for and fix:
- faceted or low-poly surfaces;
- shading artefacts and boolean cut marks;
- hard edges that should be bevelled;
- uneven panel gaps;
- flat or placeholder materials;
- parts that look simpler than the wheels next to them.
Keep the car's shape, name, Vespero Copper paint and every decision in the notes. This is a refinement, not a redesign.

Steps:
1. Render the current car from the 6 standard cameras. Review every part against the wheels and write a numbered list of rough spots, with the part, what is wrong and the planned fix. Post it to the owner before fixing anything.
2. Split the fixes between workers by part.
3. Re-render the same 6 cameras plus close-ups of each fixed area. Review again, repeating until nothing on the list is left.

Deliverables, in /home/agent/output:
- Vespero_V12_refined_studio.blend and Vespero_V12_refined_dusk_road.blend, packed;
- the 6 final renders for each scene;
- a before/after sheet for every fixed area;
- the updated source scripts;
- a short changes.md.

GPU: this team gets one GPU worker, the owner's RTX 4070 (8 GB). In your proposal, give `gpu: true` to the one worker that does the heaviest Blender work (the final renders and the close-ups). On that computer, render with Cycles on the GPU (Preferences > System > CUDA or OptiX, device GPU) and check in its log that the GPU is really used. The other workers render previews with Eevee or Cycles on the CPU.

At the end, also download every deliverable to this PC, into <folder on the PC>\output.
