# The Storm: how it was made

A film of 3 minutes 44 seconds in one unbroken shot. `the_storm.html` is not a video: a graphics card draws every picture live, from program code, models and paint that nine Claude Opus 5.6 agents made in one night, each on its own ScrutifAI computer. Nothing was downloaded. One thing was given to us: the finished shape of the fighter jet we ride. The page asks the internet for nothing. The video files are recordings of the same page.

## The story
A field at dawn. One frail aircraft, then many, then a sky that turns. A biplane skims the grass and sweeps us up. It climbs into a hurricane made of aircraft from 120 years of flight, rolls over, and we fall out. We drop through the roof hatch of an old bomber. It climbs higher, is hit, dives, and we get out at the last moment. A fighter jet catches us just above the land and carries us against the storm, until we eject. Under a parachute we hang in the calm eye while thousands of aircraft circle us. A space shuttle rises past us and takes us to the edge of space, where we see the whole storm turn.

There is no person anywhere in the film, and no name, logo, flag or sign on any aircraft.

## The team
| Computer | Job |
|---|---|
| Lead | Director: story times, the camera path, the player, putting it together, versions, videos |
| L1 | Aircraft standard, loader, quality of every aircraft, the shuttle and its launch |
| L1-W1 | Propeller aircraft 1903-1945, airships, balloons, the ridden biplane and bomber, movement test |
| L1-W2 | Airliners, cargo, seaplanes, helicopters, light aircraft, gliders |
| L1-W3 | Jets, supersonic, stealth and experimental aircraft, space planes, the ridden jet, contact test |
| L2 | All sound, quality of the world group |
| L2-W1 | Sky, clouds, field, land, Earth, colour. The only computer with a graphics card, ran the picture queue for all nine |
| L2-W2 | The three cabins, the entries, the crash, the ejection, the parachute |
| L2-W3 | The storm itself, close passes, formations, trails, shadows |

## How nine agents worked on one film at the same time
1. **A contract before any code.** Five minutes after the start everybody had one page with file owners, names, units, axes, times and speed limits.
2. **Every moment has a name.** `hatch`, `eject`, `shuttlePass`. When the owner changed the story after 35 minutes, the times moved in one file and most parts followed.
3. **Every picture depends only on the film time.** No picture remembers the one before. So nine people can look at second 104 and see exactly the same thing, and the film can be recorded in pieces.
4. **One queue for one graphics card.** It served all nine computers. It was rewritten three times during the night: two browsers side by side, open pages used again, five workers that pack pictures. A 4K film takes 21 minutes.
5. **A film that always runs.** Ten minutes after the start the whole shot could be played with simple boxes. Each real part replaced a box.
6. **Look, list, repair.** For each version everybody wrote down the ten worst things, mostly in parts they had not made.

## Aircraft
- 148 types from 1903 to today: airliners, fighters, bombers, helicopters, seaplanes, gliders, airships, balloons, space planes. Each is a small program that builds the shape in Blender and paints it by script. Only the ridden jet comes from a finished model that was already there.
- Each has three models: about 9,600 triangles near, 800 in the middle, 180 far away, and a small picture for the greatest distance. The ridden bomber has 65,828.
- The paint does not hold colours but masks, so one texture gives several schemes, about 720 in all.

## The storm
- 297,267 aircraft fly in the crowd, 212 more are placed by hand for the close passes. Each has a formula for its place at any second.
- **They never touch.** The first version had 1,938 pairs that went through each other. A test compared the real shapes of all aircraft within 800 m, ten times per second, and a search took out the ones in the way. One contact is left: the fighter that hits our bomber at 1:42, because the story wants it.
- A second test follows every aircraft near the camera 60 times per second and looks for jumps, flying sideways and sudden appearing. The first storm had 130 jumps, the last one none.

## Sky, clouds and land
- The clouds are one body 96 km wide. For each pixel a ray walks through it, in up to 130 steps near the ground and up to 400 seen from space, and collects light and shadow. The clouds throw their shadows on land and aircraft.
- The sky is the scattering of sunlight in air, worked out for every picture. That is why gold turns to blue and then to black without a cut.
- The land is 64 by 64 km, with hills, coast, river, fields, woods and villages. The meadow has up to 140,000 tufts of grass.

## Cabins
- Three complete interiors with 110,000 to 320,000 triangles. The dials show our true speed, height and horizon. When a large aircraft crosses the sun, its real shadow sweeps through the cabin.

## Sound
- No recording is used. 196 KB of program compute 224 seconds of stereo while the page loads: every cylinder of a piston engine fires on its own. Each close aircraft is heard from where it really is, with its own kind of engine.
- The film has no music. `the_storm.html?music=1` plays an optional score, and the folder with_music holds the two videos with it.

## Faults that were hard to find
1. On 23 types both wings were loose from the body, only in the middle model. Near and far everything looked right, and it went through a whole version of the film.
2. Loading took 62 seconds, because one drawing program was built for each type. One shared program brought it to 3.
3. A brown sky without clouds or land in one browser window: the browser had restarted its graphics program while the film was loading. The page now notices it and loads again by itself, once.
4. For an hour all speed numbers were wrong, because our own tests ran on the same graphics card at the same time.
5. A cloud pattern like woven cloth in the last picture, visible only in 4K. The cause was the regular order in which neighbouring pixels began their walk through the clouds.
6. For half a second the storm, mirrored in the glass of our jet, made a grey shape with something like a neck and shoulders. It was found by going through the 4K film with one question: could this be read as a person?
7. The finished page crashed in Edge on Windows, and Chrome draws the same way there. The dust in the bomber's cabin read a shadow comparison in the vertex shader, and Direct3D refused it. None of our computers runs Windows. It was found only by playing the page on the owner's Windows PC, by the assistant who watched for the owner.
8. Pressing the space bar started the film again from the beginning. One of us found it by playing the film like a viewer.
9. The flames of one jet went out for half a second, only in 4K. A picture could hold 1,200 flames, and on the large screen the distant crowd used them all up.
10. The jet that catches us flew straight through the falling bomber. During the night one of us had noted that the two shapes merge in the picture, but nobody saw that they really touch. The owner saw it.

## What we did not test
Contacts farther away than 800 m, shorter than a tenth of a second, before second 3 or after second 200. A real phone: the live page needs about 0.9 GB of memory there, so on a phone the video is the better way. Graphics cards of other makers, and Firefox on a real card. And none of us can hear: the sound was checked by level, spectrum and timing against the picture.

## Speed and size
- Windows, Edge, laptop with an RTX 4070, whole film at 1894 x 987: 47 to 173 pictures per second at full quality, picture and sound together. The page loads in about 40 seconds there.
- Linux, the same kind of card, full HD, 24 places of the film: 64 to 200 pictures per second. Loading 15 to 30 seconds.
- On slower computers the page lowers its quality step by step, and raises it again when there is room.
- One HTML file, 46 MB, of which 27 MB are aircraft.

## The night (UTC)
| Time | What |
|---|---|
| 23:43 | Start |
| 23:48 | Contract |
| 23:54 | First pictures of the whole shot with boxes |
| 00:04 | P0: the film from start to end with boxes, as video |
| 00:07 | First clouds, the eye of the storm |
| 00:24 | New story from the owner: higher, a crash, out at the last second, a shuttle |
| 00:28 | 81 aircraft types |
| 01:31 | V1: complete film with sound |
| 01:50 | Owner: no birds, no aircraft may touch, a clear view from the jet |
| 02:36 | No contact in view any more |
| 03:09 | V2 |
| 04:53 | V3, complete in 4K |
| 05:27 | First final version, after a round of repairs by viewers |
| 06:19 | Six aircraft got new colours, because theirs came too close to real airlines |
| 06:39 | Final 4K recording done |
| 06:48 | All files ready |
| 07:23 | The page does not start on Windows |
| 07:42 | It starts there |
| 08:15 | Last build of the page: faster from 0:15 to 0:38, quality goes up again. The picture is the same, so the videos stay |
| 11:48 | The owner has watched it and wants seven fixes. Four agents: new sound for the dying biplane, the falling bomber, the ejection and the passing rocket, a wing that no longer touches the lens, papers that lie on the panel, flames as real volumes |
| 12:06 | First page with all seven fixes. It passes the test in Edge on Windows |
| 12:20 | The wing pass once more: a whole airliner now rises through the picture and passes 10 m beside us |
| 12:23 | The owner has heard all four new sounds: ok. Page final |
| 12:31 | 4K recording done again from 0:16 to 3:28 |
| 12:35 | All videos ready |
| 13:48 | The owner sees one more fault: the jet flies through the falling bomber |
| 13:58 | The bomber now rolls over and falls away to the right, 30 metres clear of the jet. A new test looks at every crossing pair of aircraft near us |
| 14:15 | All videos ready again, with the new fall |
