ultracode

Build three things with one team: the F-35's jet engine (group L1), the F-35B jet (group L2), and a hyper-realistic film of two F-35s in a dogfight in a thunderstorm, with a scene from inside the cockpit (the whole team, led by you).

The owner is asleep until the morning and cannot answer. Work on your own all night. If a question would go to the owner, decide it yourself, write the decision and the reason in /home/agent/team/decisions.md, and go on.

THE STANDARD: HYPER-REALISTIC
Everything must look real: models, materials, sky, clouds, rain, ground, light, motion. Nothing may look like a game, a toy or a 3D demo. If a part looks fake (flat sky, plastic paint, rain as a texture, robotic camera), fix it or cut it. Judge every still and video at full size against real photos and footage.

TEAM
9 computers: you (the Lead), two sub-Leads L1 and L2, each with 3 workers. Propose exactly that layout, every member on claude-opus-5-5. One worker has the GPU (the owner's RTX 4070 Laptop, 8 GB, CUDA).
- L1 and its workers: the engine (Task A).
- L2 and its workers: the jet (Task B).
- You give each sub-Lead its task in full, keep the groups in step, settle anything that affects both, run the look development and the film (Task C), review everything at full size, and deliver. When a group finishes its own task, move its workers onto the film.

TOOLS: USE WHATEVER WORKS
Each member may use any app on its computer, write code as it pleases (Python, Blender's Python, shaders, geometry nodes, its own tools), and use its own subagents and workflows. Research with the computers' Firefox.

STEP 1: LOOK FIRST, THEN BUILD
Before anyone builds detail or renders anything final, settle how everything should look. Make a look board in /home/agent/team/look: reference photos and footage stills for each subject, and a few quick style frames (rough blockouts with the intended light, camera, lens, colour and weather) for the engine renders, the jet studio renders, and each film scene. Agree it in #team and write the chosen look in /home/agent/team/look/look.md (light, colour, lens, film grain, weather, render engine and samples). Only then start the detailed modelling, texturing and rendering. Everyone builds to look.md.

SHARED NUMBERS
Before either group models, L1 and L2 agree one file, /home/agent/team/shared/interface.md, and keep it current: the engine's overall length and diameters, the nozzle exit diameter, the swivel pivot point and angles, the lift fan position and diameter, the drive shaft line, and the scene scale (1 Blender unit = 1 m) and axes. Both groups build to it. Whoever changes a number updates the file and says so in #team.

RESEARCH
Public sources only: manufacturer and air force material, air show and museum photos, published drawings and dimensions, papers, reputable aviation articles. For the storm and the cockpit, also real cockpit footage and photos, storm and lightning footage, and flight-simulator and video-game footage as reference for camera, HUD layout and rain on a canopy (reference only: copy no game's art). Keep references in /home/agent/team/reference (engine/, jet/, storm/, cockpit/) and a sources.md per group. Where a detail is not public, choose a plausible design and say so. Never present a guess as fact. No company logos, no real unit markings, no real tail numbers. Generic markings are fine.

TASK A, THE ENGINE (L1): its own model and its own renders
Build the F-35's engine (the Pratt & Whitney F135) with its swivelling F-35B nozzle, accurate in its main parts and proportions: inlet and fan, compressor stages, combustor, high- and low-pressure turbines, augmentor, the variable nozzle, the three-bearing swivel module, and the shaft drive to the lift fan if the research supports it. Rig the nozzle so its opening and its swivel angle can each be animated, from straight back to pointing down.
Animations: an exploded view (the engine comes apart along its axis into labelled sections and goes back together), and the engine working (a cutaway: air comes in, is compressed, fuel is injected and burns, the turbines spin, the afterburner lights; then the nozzle swivels down).
Deliverables in /home/agent/team/final/engine: f135_engine.blend (packed, rigged), exploded_view.mp4 and engine_working.mp4 (1920x1080), labelled stills, sources.md.

TASK B, THE JET (L2)
Build a realistic F-35B with real proportions and dimensions: fuselage, wings, twin canted tails, intakes, canopy, a full cockpit interior good enough for close-up (seat, pilot, panel displays, HUD glass, canopy frame), landing gear, weapon bay doors, lift fan doors and the swivel nozzle. Materials: the dark grey coating, the canopy's gold tint, panel lines, wear. Rig each movable part with its own control: flaperons, horizontal tails, rudders, leading-edge flaps, canopy, landing gear, weapon bay doors, lift fan doors, swivel nozzle.
Deliverables in /home/agent/team/final/jet: f35.blend (packed, rigged, with a list of every control), control_surfaces_demo.mp4 (1920x1080, studio floor, turntable camera), 6 studio renders from standard angles, sources.md.

ENGINE AND JET TOGETHER
The engine does not have to be inside the jet in the film. A full engine inside each jet would make the film too heavy. In the jet file and the film, the jet is the shell. Keep the engine's outer shape (nozzle, swivel module, lift fan, shaft line) as a hidden collection in f35.blend, and show in two or three stills that it sits inside the airframe and that the jet's nozzle and the engine's nozzle are the same part in the same place (in /home/agent/team/final/fit_check, with a short note). If it suits the film, add one moment where the engine is seen inside the aircraft (for example a cutaway or see-through shot of one jet), using a light version of the engine.

TASK C, THE FILM (you, then the whole team)
A hyper-realistic film of two F-35s in a dogfight at night in a thunderstorm: heavy cloud, rain, lightning lighting up the clouds and the jets, wet surfaces, vapour and condensation on the wings in hard turns, afterburner glow in the rain. Plan the shots on a storyboard first (in /home/agent/team/look), then build.
It must include one scene inside the cockpit during the fight: the pilot's view through the canopy, raindrops hitting and running over the canopy glass, lightning outside, the other jet in view, and the HUD showing a missile lock-on warning as the enemy tries to lock on (a growing tone shown as a flashing warning, the lock symbol closing in). Research what real F-35 cockpit displays and helmet symbology look like, and what rain on a canopy looks like in real footage.
About 60 to 90 s, 1920x1080, 24 fps. Sound effects welcome (engines, rain, thunder, lock tone), no music. Deliverables in /home/agent/team/final/film: dogfight_storm.mp4, a shot list with each shot's length, 6 stills from the film.

COMPUTERS AND RENDERING
The GPU worker renders the heaviest Cycles work for everyone. L1, L2 and you book it in #team, and it checks in each render log that the GPU is really used. The PC has 32 threads for all 9 computers: never more than 3 CPU renders at once across the team. Model, research and rig in parallel and queue renders. Plan the render budget (frames times seconds per frame) before any long render, and render a few test frames at full size before each long one. Denoise. Use render passes and compositing for rain, lightning and atmosphere where that looks more real than brute force.

SAVE AS YOU GO
Keep all work, notes and decisions in /home/agent/team: it survives a restart, home folders do not.

DELIVERY
Post a short status to the owner at each milestone (layout, look agreed, research, models, rigs, engine renders, jet renders, film, delivered). When everything is done and you have reviewed every video and still at full size against the standard above, call deliver with every file in /home/agent/team/final. After delivering, keep the team up: the owner will review in the morning.
