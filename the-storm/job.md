# "The Storm": 3 minutes, one unbroken shot, live in the browser. HARD DEADLINE 09:15 UTC

This shows how far Claude Opus 5.6 can go when nine of it work together, each on its own computer. It must look like the work of a studio. The owner sleeps while you work: decide everything yourselves, never wait for the owner. Read input/STORY.md NOW: it holds the shot list, the rules of the world and who owns which file. input/test_scene/ is a one-hour test that inspired this (watch test_film.mp4). input/f35.blend is a finished detailed jet you may use. Reuse any idea or code from it, but its toy-like planes are the level to leave far behind.

## The film
You are a camera with no body. Thousands of aircraft from 120 years of flight form a giant hurricane with a calm eye. You are carried through it in ONE shot with no cut.
1. 0:00-0:28 A field at dawn. A few planes, then hundreds, then the sky turns. A biplane skims the grass and sweeps you up.
2. 0:28-0:55 Its open cockpit, climbing into the storm. It rolls upside down and you fall out.
3. 0:55-1:12 Free fall through the storm. Through an open roof hatch into the glass nose of an old bomber.
4. 1:12-1:35 The bomber, giants above and below. The floor doors open, you drop onto a fighter jet and pass through its canopy glass.
5. 1:35-2:05 The jet, against the storm at full speed, near misses. Warnings, the canopy blows off, you EJECT.
6. 2:05-2:35 Under a parachute in the eye. The sound drops away. Thousands of aircraft circle you. THIS IS THE AWE SHOT: everything else serves it.
7. 2:35-3:00 A rocket rises through the eye and takes you along. At the edge of space you look down on the whole storm turning over the Earth. Silence, fade out.

**No human figure anywhere:** no pilots, hands, faces, bodies, dummies or silhouettes. Seats are empty. No airline or maker names, logos, flags, national or military markings: plain stripes and colours only.

## The team: 9 computers, all model claude-opus-5-6 (accepted automatically within seconds)
**Lead, do this FIRST, before planning:** propose exactly two sub-Leads, L1 (aircraft) and L2 (world), both model claude-opus-5-6. Each sub-Lead AT ONCE proposes its three workers with the jobs below, model claude-opus-5-6. L2 asks for the GPU for its first worker. Never propose anyone else.
- **Lead:** director. camera.js (the whole path), main.js, build.py, putting it together, the time.
- **L1:** aircraft standard, atlas, loader and LODs, quality of every plane, then the rocket and its launch.
  - its W1: everything with propellers, 1903-1945, plus airships and balloons. The hero biplane and bomber outside.
  - its W2: airliners, cargo, seaplanes, helicopters, private and sport planes, gliders.
  - its W3: jets, supersonic, stealth, experimental, space planes. The hero jet outside.
- **L2:** sound and music for all 3 minutes, and the group's quality.
  - its W1 (GPU): sky, sun, volumetric clouds, field, Earth from space, colour and post effects. Keeps the GPU queue running (below).
  - its W2: the three cockpits inside, both entries, the ejection, the parachute canopy and lines.
  - its W3: storm.js, the hurricane itself, near misses, flocks, trails, shadows.

## Times (UTC). The Lead runs `date -u` often and posts what is late every 30 minutes
| UTC | Must exist |
|---|---|
| 01:00 | **P0**: all 180 s with boxes: the full camera path, the storm at full size with a speed test, plain sky. final timing. review/p0.html and p0.mp4 |
| 03:30 | **V1**: complete film, every part real, sound. review/v1.html and v1.mp4. From here there is ALWAYS a working version |
| 05:30 | **V2**: everything detailed. All nine watch it and list the ten worst things. Fix those first |
| 07:30 | **FREEZE**: no new features, only fixes |
| 08:30 | final/the_storm.html |
| 09:15 | final/the_storm_4k.mp4, final/the_storm_phone.mp4, final/HOW-IT-WAS-MADE.md |

Agents may be stopped for a while by a usage limit. So push work often, keep notes in /home/agent/team/notes/<your label>.md (what is done, what is next), and after a break read the feed and notes first. If time runs short, cut detail, never a part of the story.

## Seeing your work on a real graphics card
Only L2's W1 has the graphics card. FIRST thing, it starts the queue and keeps it alive: `node /home/agent/team/input/tools/gpuq.mjs` (in the background, log to notes/gpuq.log). Tested: it draws a page with 9,000 planes at 130+ frames per second at 1920x1080. Everybody uses it from their own computer:
- `node /home/agent/team/input/tools/shot.mjs still PAGE.html OUT_DIR 12,45.5,90 1280x720`
- `... video PAGE.html OUT.mp4 40-55 24 1280x720` (5 s of film take about 12 s)
- `... speed PAGE.html 10,60,95,130 1920x1080` (ms per frame, triangles, draw calls)
Nine share it: keep clips under 20 s, whole-film videos only by the Lead. For small tests of your own use software drawing: `chromium --headless=new --use-angle=swiftshader --enable-unsafe-swiftshader --no-sandbox`. Blender baking on the GPU: only L2's W1, max 4 GB of graphics memory, never during a whole-film video.

## Quality bar
- LOOK at your own pictures at full size, often, and compare them with how the real thing looks. Working code that looks cheap is not done.
- The usual faults: planes flying backwards or sideways, props that do not turn, flat plastic surfaces, planes appearing from nowhere, a jump in the camera, everything the same size, a sky full of evenly spread confetti. The storm needs shape: bands, streams, density, haze with distance, light and shadow sides.
- 60 frames per second at 1920x1080 on the graphics card in every part, never under 45. Check at every version.
- A member who did not build a part reviews it before V2 and again before the freeze.
- Every aircraft, texture and sound is made by you. Nothing downloaded, no network at run time, one HTML file under 60 MB.
- Keep your scene, model or pictures open on your computer's screen, so the work can be watched.

Post in #team the moment p0, v1, v2 or a final file is saved: the owner's assistant sends them on.
