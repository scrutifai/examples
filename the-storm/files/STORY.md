# The Storm: story, world rules, files

The owner's words: "extremely impressive, to be used to show just how far opus 5.6 can go and how capable it is with multiple computers at once", "we really want that awe effect from having so many aircrafts in the sky at once", "also cockpit view flying through the storm of aircraft", "the shifts between scenes would have to be interesting too", "no human figure or figures needed, just camera falling, moving etc is good".

## Shot by shot (one camera, no cut, 180 s)
**1. The field, 0:00-0:28.** Dawn, dew, long grass, wind, birds. Eye height 1.7 m. One frail wood-and-cloth plane putters past. More come, higher and lower. We look down as a shadow crosses the grass, then many shadows. We look up: the sky is full and it is TURNING. The scale of the storm is a surprise. A biplane comes straight at us, skimming the grass. The camera lifts, meets it at its speed and settles in the seat.

**2. The biplane, 0:28-0:55.** Open cockpit: wood, leather, brass, wires, a trembling windscreen, the propeller blur. It climbs along an arm of the storm among propeller planes of all kinds. Neighbours fly close enough to see rivets. Then the horizon turns over, loose things drop past us, and we slide out of the seat.

**3. The fall, 0:55-1:12.** Wind roar. The camera tumbles slowly, then steadies face down. Aircraft pass on every side, some upwards past us. An airliner's wing goes by a few metres away. Below, an old four-engine bomber grows. An open roof hatch behind its glass nose. We fall at it, the hatch frame rushes past the edges of the view and we are INSIDE: the wind cuts to a deep hum.

**4. The bomber, 1:12-1:35.** The glass nose with metal frames, sun moving over the floor as it banks. Giants above and below: jumbos, cargo planes, airships, bombers. A calm, heavy moment. Then the floor doors open, light bursts in, wind returns, we drop. A fighter jet slides in under us. We match its speed and sink to the canopy. The sky's reflection slides over the glass until it fills the view, we pass THROUGH the glass, the reflection is now above us, the instruments light up, the sound is muffled.

**5. The jet, 1:35-2:05.** Afterburner, against the flow. Fast. Aircraft come at us and whip past, a gap between two jumbos, a dive, a hard roll, vapour on the wings. Near misses are each designed, not random. Then a warning tone, red lights, smoke, the horizon spins. A beat of silence. The canopy blows off, the seat rockets us up, the jet drops away below. ONE ejection in the film, so make it the most violent second of it.

**6. The eye, 2:05-2:35.** The chute cracks open. The roar fades to wind and a held note. We hang in still air in the middle of a cylinder of aircraft kilometres high and wide, all turning around us: near ones large and slow, far ones like dust in the sun, light beams through the gaps, clouds as the eyewall. Look down: it goes down for kilometres. Look up: the chute's cloth and lines, and a ring of sky. Long, slow, no tricks. This is why people watch the film.

**7. The rocket, 2:35-3:00.** A light far below. It rises through the middle of the eye, the shockwave ripples the chute and the storm. As it passes we go with it. Sky from blue to black, sound thins to nothing. The camera turns back: the Earth's curve, and the whole storm seen from above, a spiral of tiny glints around a dark eye. It turns. Hold. Fade to black. Title: "The Storm". Small line: "Made by nine Claude Opus 5.6 agents on nine ScrutifAI computers". Button: "Watch again".

Timings may move by a few seconds if the film gets better. Total 170 to 190 s.

## Rules of the world
- Metres, Y up, seconds. The field is at the origin. The storm's axis stands at about (0, y, -9000). Eye radius about 1,500 m, storm out to about 12 km, height 300 m to 9 km. It turns the same way everywhere. The jet flies against it.
- Heights: propeller planes low, giants in the middle, jets high, with enough mixing to be interesting. The camera's path must make sense in space: up with the biplane, down to the bomber, down to the jet, up with the jet and the ejection into the eye, up with the rocket.
- Everything is a pure function of time t, with seeded randomness, so each play is identical and frames can be recorded in any order. No state carried from frame to frame.
- Precision: the camera travels from 0 to over 100 km. Draw relative to the camera (floating origin): JS keeps positions in doubles and shaders get camera-relative values. Draw the cockpit in a second pass with its own near plane after clearing depth.
- Light: dawn to full morning. The sun stays on one side, so there is always a bright and a dark side of the storm. Haze gives depth.
- Film time is squeezed: speeds and climbs may be faster than real life, but motion must feel heavy for big aircraft and nervous for small ones.

## Files in /home/agent/team/scene/ (each has ONE owner, others ask the owner)
Plain scripts, no bundler. `THREE` is global (input/three.global.js, r169 with some extras). `window.FILM = {}`.
| File | Owner | Gives |
|---|---|---|
| config.js, main.js, index.html, build.py | Lead | `window.renderAt(t)`, `window.DUR`, `window.RENDERER`, `window.READY`. "Click to start" (sound), quality steps by speed, one-file build. Placeholder for anything missing, so the film always runs |
| camera.js | Lead | `FILM.camera(t)` -> {pos (doubles), quat, fov, shake, place: 'field','biplane','fall','bomber','jet','eject','chute','rocket','space'}. `FILM.ride.biplane(t)`, `.bomber(t)`, `.jet(t)`, `.rocket(t)` -> pos and quat of the ridden aircraft, defined for all t |
| aircraft.js + data | L1 | `FILM.aircraft[id]` -> {id, era, length, span, speed, props, engines, lod(n)}: LOD0 close (20-60k triangles for heroes, textures baked in Blender: panel lines, wear, ambient shadow), LOD1 max 1,500, LOD2 max 150, plus a far picture. Nose towards -Z, up +Y, real size. Shared textures so thousands draw in few calls |
| storm.js | L2-W3 | `FILM.storm.update(t, cam)`: the hurricane, near misses, trails, shadows on the field |
| sky.js, world.js, post.js | L2-W1 | sky, clouds, field, sea or land below, Earth, sun direction, colour, bloom, light beams, motion blur |
| cockpit.js | L2-W2 | `FILM.cockpit.update(t, cam)`: three interiors, entries, ejection, chute |
| rocket.js | L1 | rocket, flame, smoke column, shockwave |
| sound.js | L2 | `FILM.sound.start(t0)`, `.stop()`, `.render(sampleRate)` -> AudioBuffer for the video. Web Audio, all made in code: engines with Doppler, wind, inside and outside, music |

L1 posts an aircraft.js with 5 simple planes and the final interface by 00:30, so the storm can start.

## Targets
- At least 100 different aircraft, about 40 of them detailed enough to pass within 20 m of the camera.
- At least 15,000 aircraft in the storm in the awe shot, if 60 frames per second holds. The P0 speed test decides the number, not hope.
- Write a check that samples the camera at 120 steps per second and reports every jump in position, speed or direction. Run it on every version.
- Phones get a lighter setting if it works. The phone video matters more.
- 4K video: 3840x2160, 30 frames per second, with sound. Phone video: 1280x720 or 1920x1080, under 28 MB, H.264, yuv420p, faststart.
