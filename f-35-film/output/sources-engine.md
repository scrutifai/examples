# Sources: F135-PW-600 engine with Rolls-Royce LiftSystem (final/engine)
Team ScrutifAI "F-35 engine, jet and storm dogfight", engine group L1 (L1, L1·W1 research + cold section + lift system, L1·W2 hot section + 3BSM + nozzle + FX, L1·W3 look, materials, animation, renders). Compiled by L1·W1, 2026-12-20 23:38 UTC; updated 2026-12-21 07:55 UTC after the restart (section H, Resume).

Rules followed: public sources only (manufacturer and air-force material, museum and air-show photos, published dimensions, reputable articles). Reference images were used for research only; no logos, unit markings or tail numbers are reproduced in the models. Anything not stated by a source is marked **(P) plausible design** and is never presented as fact.

Contents: A. text sources, B. reference images, C. sourced facts, D. proportions measured from photos, E. plausible design choices, F. hot section / 3BSM / nozzle (L1·W2), G. render assets and credits, H. how the model is built.

## A. Text sources (L1·W1)
| # | URL | What it gives | Licence |
|---|---|---|---|
| T1 | https://en.wikipedia.org/wiki/Pratt_%26_Whitney_F135 | Spec tables -100 and -600 (cites P&W F135engine.com, Code One, Bevilaqua); augmentor vanes; 15-flap nozzle; lift fan drive by LP shaft extension + clutch, ~30,000 shp | CC BY-SA (text quoted as facts only) |
| T2 | https://en.wikipedia.org/wiki/Rolls-Royce_LiftSystem | LiftFan 50 in two-stage contra-rotating hollow Ti blisks, upper stage with variable IGVs, composite interstage vanes, VAVBN, carbon-carbon dry plate clutch with mechanical lock-up, 90 deg bevel gearbox, 3BSM 95 deg in 2.5 s, fueldraulic actuators, thrust split; cites Rolls-Royce, The Engineer 2011, Aviation Week 2011, Bevilaqua 1997 | CC BY-SA |
| T3 | https://en.wikipedia.org/wiki/Pratt_%26_Whitney_F119 | F119 (core ancestor of the F135) layout for internal proportions | CC BY-SA |
| T4 | https://www.dvidshub.net/image/8046535/frce-marks-first-with-new-f-35-component | "A fully assembled lift fan clutch for the F-35B" (FRCE, 22 Aug 2023), photo of the real clutch | Public domain (DVIDS) |
| T5 | Bevilaqua, "The Shaft Driven Lift Fan Propulsion System for the Joint Strike Fighter", AHS 53rd Forum 1997 (cited in T2) | Clutch friction only at low engine speed, then mechanical lock-up | cited via T2 |
Raw wikitext copies: L1/research/wiki_*.wikitext (pulled 21:34 UTC).

## B. Reference images
### B.1 Research set (L1·W1, /home/agent/team/reference/engine)
| File | Source page | Shows | Licence |
|---|---|---|---|
| commons_Sdd_f135_018.jpg | https://commons.wikimedia.org/wiki/File:Sdd_f135_018.jpg | F135 (CTOL) on a sling, near side view (~9 deg off): fan case, isogrid bypass case, AB duct, nozzle, full external dressing, accessory gearbox underneath. **Main proportion reference** | Public domain (USAF) |
| commons_F_35B_STOVL_Engine_and_Lift_Fan.jpg | https://commons.wikimedia.org/wiki/File:F-35B_STOVL_Engine_and_Lift_Fan.JPG | NASM Udvar-Hazy: X-35B propulsion hardware (JSF119-611 + Rolls-Royce LiftFan + shaft), 3/4 front view. LiftFan dressing, gearbox band, vane box, clutch end of shaft | CC BY-SA 3.0 |
| commons_Pratt_Whitney_F135_at_the_Steven_F_Udvar_Hazy_Center_Dec_2017_1.jpg | https://commons.wikimedia.org/wiki/File:Pratt_%26_Whitney_F135_at_the_Steven_F._Udvar-Hazy_Center,_Dec_2017_1.jpg | Same display, other light | CC BY-SA 3.0 |
| commons_W2_x35b_propulsion.jpg, commons_W2_udvar_2.jpg | Commons (Udvar-Hazy, fetched by W2) | LiftFan close-up 3/4 (inlet ring, IGV actuation band, harnesses, ribbed lower duct, vane box basket); display from the other side | CC BY-SA |
| commons_Replica_model_of_the_Pratt_Whitney_F135_turbofan_and_the_Rolls_Royce_L.jpg | https://commons.wikimedia.org/wiki/File:Replica_model_of_the_Pratt_%26_Whitney_F135_turbofan_and_the_Rolls-Royce_LiftSystem_of_the_Lockheed_Martin_F-35B.jpg | P&W F135-PW-600 + LiftSystem replica, Paris 2007: lift fan, clutch, shaft, fan face with radial vanes, roll post duct, 3BSM down | CC BY-SA 3.0 |
| commons_W2_lebourget_f35a.jpg, commons_W2_bourget2009_218.jpg, commons_W2_fia2014.jpg, commons_W2_f35_engine.jpg | Commons (fetched by W2) | Same replica from the front right; air show engine displays | CC BY-SA |
| commons_US_Navy_120120_D_BW835_019_...jpg | https://commons.wikimedia.org/wiki/File:US_Navy_120120-D-BW835-019_Secretary_of_Defense_Leon_E._Panetta_and_Congressman_Steny_Hoyer_(D-Md)_are_shown_the_engine_of_the_F-35_Joint_Strike_Fi.jpg | Real F-35B 3BSM + nozzle swivelled down under the aircraft, people for scale, dressing on the 3BSM | Public domain (US Navy) |
| commons_Hover_fan_of_the_Lockheed_F35B.jpg | https://commons.wikimedia.org/wiki/File:Hover_fan_of_the_Lockheed_F35B.jpg | Rear of the F135 with nozzle down | CC BY 2.0 (Steve Jurvetson) |
| commons_F_35A_Lightning_II_Joint_Strike_Fighter_Powerplant_on_display_at_Centenary_of_Mi.jpg | https://commons.wikimedia.org/wiki/File:F-35A_Lightning_II_Joint_Strike_Fighter_Powerplant_on_display_at_Centenary_of_Military_Aviation_2014.jpg | F135-PW-100 display: polished conical spinner, first fan stage directly behind it (no IGV row on the CTOL engine), case flanges | CC BY-SA 3.0 |
| commons_Pratt_Whitney_F135_PW_100_engine_mock_up_..._2015_Australian_Inter.jpg | https://commons.wikimedia.org/wiki/File:Pratt_%26_Whitney_F135-PW-100_engine_mock-up_on_display_at_the_2015_Australian_International_Airshow.jpg | F135-PW-100 mock-up | CC BY-SA 3.0 |
| commons_F135_undergoes_AMT_at_Arnold_AFB_210902_F_KN521_0032.jpg / _0043.jpg | https://commons.wikimedia.org/wiki/File:F135_undergoes_AMT_at_Arnold_AFB_210902-F-KN521-0032.jpg | F135 in AEDC sea-level test cell 3 (real hardware, dressing, test-cell light) | Public domain (USAF) |
| commons_Pratt_Whitney_F135_140925_F_RS654_003.jpg | https://commons.wikimedia.org/wiki/File:Pratt_%26_Whitney_F135_-_140925-F-RS654-003.jpg | F135 at AEDC after accelerated mission testing | Public domain (USAF) |
| commons_F_35_Lightning_engine_undergoes_corrosion_testing_at_AEDC_3181845.jpg | https://commons.wikimedia.org/wiki/File:F-35_Lightning_engine_undergoes_corrosion_testing_at_AEDC_(3181845).jpg | F135-PW-100 in salt-corrosion test | Public domain (USAF) |
| commons_Lakenheath_s_F_35_Training_Facility_..._8482927.jpg / _8482933.jpg | https://commons.wikimedia.org/wiki/File:Lakenheath%27s_F-35_Training_Facility-_Enhancing_Skills_and_Readiness_(8482927).jpg | F135 on a maintenance stand, close dressing detail, 2024 | Public domain (USAF) |
| commons_F135cad.jpg | https://commons.wikimedia.org/wiki/File:F135cad.jpg | Small CAD render of the CTOL F135 front + externals | Public domain |
| commons_Lockheed_Martin_F_35B_Lightning_II_cutaway_with_liftfan.jpg | Commons (fetched by L1) | LM top-view cutaway of the F-35B: lift fan behind the cockpit (centre measured at ~5.1 m from the nose on this small image) | see file page |
| commons_F_35B_Joint_Strike_Fighter_thrust_vectoring_nozzle_and_lift_fan.png | https://commons.wikimedia.org/wiki/File:F-35B_Joint_Strike_Fighter_(thrust_vectoring_nozzle_and_lift_fan).PNG | Schematic of LiftSystem airflow (not to scale) | CC BY 3.0 (Tosaka) |
| commons_Jet_engine_F135_STOVL_variant_s_thrust_vectoring_nozzle_N.png | https://commons.wikimedia.org/wiki/File:Jet_engine_F135(STOVL_variant)%27s_thrust_vectoring_nozzle_N.PNG | 3BSM schematic, straight and vectored (not to scale) | CC BY 3.0 (Tosaka) |
| commons_Lockheed_Martin_X_35B_STOVL_DPLA_..._page_2/3.jpg | Commons (NASM via DPLA) | X-35B airframe at Udvar-Hazy (jet reference) | CC0 |
| dvids_8046535_F-35B_lift_fan_clutch_assembled_FRCE_2023.jpg | T4 | Real F-35B lift fan clutch: grey cylindrical housing ~2x as long as wide, white hydraulic manifold on top, steel pipes, flanged ends, yellow protective covers | Public domain |

### B.2 Look board (L1·W3, /home/agent/team/look/board, Wikimedia Commons; see each file page for licence and author)
| file | page | licence | author | description |
|---|---|---|---|---|
| 01_F135_undergoes_AMT_at_Arnold_AFB_210902_F_KN521_0032.jpg | https://commons.wikimedia.org/wiki/File%3AF135_undergoes_AMT_at_Arnold_AFB_210902-F-KN521-0032.jpg | see page | | |
| 02_F_35_Lightning_engine_undergoes_corrosion_testing_at_AEDC_3181845.jpg | https://commons.wikimedia.org/wiki/File%3AF-35_Lightning_engine_undergoes_corrosion_testing_at_AEDC_%283181845%29.jpg | see page | | |
| 03_Arnoldafb_2.jpg | https://commons.wikimedia.org/wiki/File%3AArnoldafb-2.jpg | see page | | |
| 04_Flickr_DVIDSHUB_Test_Cell_Image_6_of_9.jpg | https://commons.wikimedia.org/wiki/File%3AFlickr_-_DVIDSHUB_-_Test_Cell_%28Image_6_of_9%29.jpg | see page | | |
| 05_Lakenheath_s_F_35_Training_Facility_Enhancing_Skills_and_Readiness_848.jpg | https://commons.wikimedia.org/wiki/File%3ALakenheath%27s_F-35_Training_Facility-_Enhancing_Skills_and_Readiness_%288482927%29.jpg | see page | | |
| 06_Lakenheath_s_F_35_Training_Facility_Enhancing_Skills_and_Readiness_848.jpg | https://commons.wikimedia.org/wiki/File%3ALakenheath%27s_F-35_Training_Facility-_Enhancing_Skills_and_Readiness_%288482930%29.jpg | see page | | |
| 07_Lakenheath_s_F_35_Training_Facility_Enhancing_Skills_and_Readiness_848.jpg | https://commons.wikimedia.org/wiki/File%3ALakenheath%27s_F-35_Training_Facility-_Enhancing_Skills_and_Readiness_%288482933%29.jpg | see page | | |
| 08_Pratt_Whitney_F135_140925_F_RS654_003.jpg | https://commons.wikimedia.org/wiki/File%3APratt_%26_Whitney_F135_-_140925-F-RS654-003.jpg | see page | | |
| 09_F_35_Engine.jpg | https://commons.wikimedia.org/wiki/File%3AF-35_Engine.jpg | see page | | |
| 10_Sdd_f135_018.jpg | https://commons.wikimedia.org/wiki/File%3ASdd_f135_018.jpg | see page | | |
| 11_Jet_engine_F135_STOVL_variant_s_thrust_vectoring_nozzle_N.png | https://commons.wikimedia.org/wiki/File%3AJet_engine_F135%28STOVL_variant%29%27s_thrust_vectoring_nozzle_N.PNG | see page | | |
| 12_F_35A_Lightning_II_Joint_Strike_Fighter_Powerplant_on_display_at_Cente.jpg | https://commons.wikimedia.org/wiki/File%3AF-35A_Lightning_II_Joint_Strike_Fighter_Powerplant_on_display_at_Centenary_of_Military_Aviation_2014.jpg | see page | | |
| 13_Pratt_Whitney_F135_PW_100_engine_mock_up_on_display_at_the_2015_Austra.jpg | https://commons.wikimedia.org/wiki/File%3APratt_%26_Whitney_F135-PW-100_engine_mock-up_on_display_at_the_2015_Australian_International_Airshow.jpg | see page | | |
| 14_FIA2014_14715410873.jpg | https://commons.wikimedia.org/wiki/File%3AFIA2014_%2814715410873%29.jpg | see page | | |
| 15_Salon_du_Bourget_20090619_218.jpg | https://commons.wikimedia.org/wiki/File%3ASalon_du_Bourget_20090619_218.jpg | see page | | |
| 16_Stewart_Air_Show_2017_DSC09770_31878239287.jpg | https://commons.wikimedia.org/wiki/File%3AStewart_Air_Show_2017_DSC09770_%2831878239287%29.jpg | see page | | |
| 17_US_Navy_120120_D_BW835_019_Secretary_of_Defense_Leon_E_Panetta_and_Con.jpg | https://commons.wikimedia.org/wiki/File%3AUS_Navy_120120-D-BW835-019_Secretary_of_Defense_Leon_E._Panetta_and_Congressman_Steny_Hoyer_%28D-Md%29_are_shown_the_engine_of_the_F-35_Joint_Strike_Fi.jpg | see page | | |
| 18_Defense_gov_photo_essay_120419_F_YJ486_147.jpg | https://commons.wikimedia.org/wiki/File%3ADefense.gov_photo_essay_120419-F-YJ486-147.jpg | see page | | |
| 19_EM_GOT_ENGINES_2943006296.jpg | https://commons.wikimedia.org/wiki/File%3AEM_GOT_ENGINES%3F_%282943006296%29.jpg | see page | | |
| 20_P_W_F119.jpg | https://commons.wikimedia.org/wiki/File%3AP%26W_F119.jpg | see page | | |
| 21_Pratt_Whitney_F119_PW_100_2010_04_09.jpg | https://commons.wikimedia.org/wiki/File%3APratt_%26_Whitney_F119-PW-100%2C_2010-04-09.jpg | see page | | |
| 22_Pratt_Whitney_F119_PW_100_exhaust_2010_04_09.jpg | https://commons.wikimedia.org/wiki/File%3APratt_%26_Whitney_F119-PW-100%2C_exhaust%2C_2010-04-09.jpg | see page | | |
| 23_Pratt_Whitney_YF_119_rear_USAF.jpg | https://commons.wikimedia.org/wiki/File%3APratt_%26_Whitney_YF-119_%28rear%29_USAF.jpg | see page | | |
| 24_Stewart_Air_Show_2017_DSC09742_45904656355.jpg | https://commons.wikimedia.org/wiki/File%3AStewart_Air_Show_2017_DSC09742_%2845904656355%29.jpg | see page | | |

## C. Facts table (sourced)
| Item | Value | Source |
|---|---|---|
| F135-PW-600 system length | 369 in (9.37 m) | T1 (P&W) |
| F135-PW-100 engine length | 220 in (5.59 m) | T1 |
| Max diameter | 46 in (1.17 m) | T1 |
| Fan inlet diameter | 43 in (1.09 m) | T1 |
| Lift fan inlet diameter | 53 in (1.35 m) | T1 |
| Lift fan rotor diameter | 50 in (1.27 m) | T2 |
| Weight -600 / -100 | 7,260 lb / 6,422 lb | T1 |
| Fan / HPC | 3-stage fan, 6-stage HPC | T1 |
| Combustor / turbines | annular; 1-stage HPT, 2-stage LPT | T1 |
| Bypass ratio -600 | 0.56 conventional, 0.51 powered lift | T1 |
| Lift fan | two-stage contra-rotating, hollow Ti blisks, upper stage with variable inlet guide vanes, organic-matrix composite interstage vanes, >20,000 lbf | T2 |
| Lift fan exit | variable area vane box nozzle (VAVBN) on the underside, vanes vector fore-aft | T2 |
| Lift fan drive | extension shaft on the front of the LP rotor, clutch, bevel gearbox turning 90 deg; ~29,000-30,000 shp | T1, T2 |
| Clutch | dry plate carbon-carbon (brake technology); friction engagement at low engine speed, then mechanical lock-up | T2 (Bevilaqua 1997) |
| Gearbox | must run up to 1 min with interrupted oil while transmitting full power | T2 (citation needed there) |
| 3BSM | rotates through 95 deg in 2.5 s; fueldraulic actuators at 3,500 psi; one actuator travels with the nozzle | T2 |
| Nozzle | axisymmetric, 15 partially overlapping flaps, sawtooth trailing edge | T1 |
| Augmentor | thick curved vanes with ceramic RAM coating and integrated fuel injectors, no spray bars | T1 |
| Lift thrust split | 3BSM 18,000 lbf, lift fan 20,000 lbf, roll posts 3,900 lbf total | T2 (Rolls-Royce) |
| Roll posts | two, in the wings, fed by bypass air, hydraulically actuated | T1, T2 |
| Accessory gearbox | under the engine, below the fan and compressor cases | photo B.1 commons_Sdd_f135_018.jpg (measured in D 4.1); its accessory set is (P), section E |
| Hover aux inlet | auxiliary inlet opens on top of the aircraft in hover | T1 (Code One) |
| Roles | Rolls-Royce Bristol: LiftFan turbomachinery, 3BSM, roll posts. Rolls-Royce Indianapolis: gearbox, clutch, driveshaft, nozzle | T2 |
| CTOL fan front | F135-PW-100 display shows the first fan stage directly behind the spinner (no IGV row) | commons_F_35A_..._Centenary photo |
| X-35B hardware | NASM display is JSF119-611 + LiftFan (X-35B), same layout as F135-PW-600 + LiftSystem | L1 (#L1 21:36), NASM |

## D. Proportions measured from photos (L1·W1)
### 4.1 Engine sections, from commons_Sdd_f135_018.jpg (CTOL F135, ~9 deg off a true side view; scale = 5.59 m front flange to nozzle exit; error about +-5 cm)
| Section | Length (m) | From face (m) |
|---|---|---|
| Spinner tip ahead of front flange | about 0.25 | -0.25 |
| Front frame / inlet case | 0.42 | 0.00-0.42 |
| Fan case (3 stages), flange at end | 0.73 | 0.42-1.15 |
| Intermediate case | 0.30 | 1.17-1.47 |
| Core under the isogrid bypass case (HPC, diffuser/combustor, HPT, LPT); big bolted flanges at 3.05-3.14 and 3.56-3.73 | 2.23 | 1.47-3.70 |
| Augmentor duct (CTOL) | 1.10 | 3.73-4.82 |
| Nozzle (actuator ring + flaps) | 0.77 | 4.82-5.59 |
| Fan case outer diameter (with wrap and flanges) | about 1.20 | |
| Accessory gearbox | under the engine, from the fan case rear to the HPC front (about 0.9 to 2.3 m from the face), lowest point about 0.85-0.9 m below the axis | |

### 4.2 LiftFan module, from commons_F_35B_STOVL_Engine_and_Lift_Fan.jpg (front view at shaft height; scale = inlet ring about 1.42 m; error about +-10 cm)
| Item | Value |
|---|---|
| Inlet ring top above the shaft/gearbox axis | about +0.90 m |
| Fan stages + dressing band | +0.90 to +0.20 |
| Gearbox band (shaft enters here, from aft) | +0.20 to -0.15 |
| Lower duct with vertical stiffener ribs (narrower than the fan case) | -0.15 to -0.65 |
| Vane box nozzle (louvre grid, rounded bottom) | -0.65 to -1.15 |
| Overall height inlet top to vane box bottom | about 2.05 m |
| Width with dressing | about 1.6 m; fan case about 1.45 m |

## E. Plausible design choices in the cold section and lift system (L1·W1)
| Item | Choice (P) | Reason |
|---|---|---|
| -600 front frame | 22 thick radial struts / IGVs (composite look) around a static hub; drive shaft enters the hub through a bolted coupling flange | X-35B hardware (NASM) and P&W replica show radial vanes and the shaft entering the hub; the CTOL -100 display has no IGV row |
| Fan rotor blade counts | stage 1: 22, stage 2: 31, stage 3: 39 (integrally bladed rotors / blisks, root fillets) | typical low-bypass military 3-stage fan solidity; counts not public |
| Fan stator counts | 36 / 44 / 52 (exit guide vanes) | co-prime with the rotor counts, like real designs |
| HPC | 6 rotor stages on one drum: 33, 41, 49, 57, 63, 69 blades; stators incl. variable IGV + exit guide vanes: 38, 46, 54, 62, 70, 78, 86 | counts not public |
| HPC variable stators | IGV + S1 + S2 variable, 3 unison rings, one lever per vane, actuator + bellcrank at theta 62 deg | common practice on modern HPCs |
| Flowpath | fan tip r 0.545 -> 0.505, hub 0.20 -> 0.30, splitter r 0.44, HPC tip 0.355 -> 0.33, hub 0.24 -> 0.27 (meets W2's prediffuser 0.27-0.33) | fits 1.09 m inlet and ~0.56 bypass ratio area split |
| Intermediate case | 8 bypass struts, 10 core struts, mount trunnions at +-X (Y 8.70) | typical |
| Accessory gearbox | under the engine Y 8.40-9.50, fuel pump + metering unit and PMA on the front face, starter/generator + hydraulic pump on the rear face, lube module, oil tank, 2 filters; lowest point -0.739 (limit -0.75) | location from the SDD photo; accessory set plausible |
| FADEC | two boxes on the lower fan case sides (theta 124/236 deg) | AEDC photo shows a large connector box on the fan case |
| Externals | ~100 routed tubes in three sizes (steel, copper and bare-steel mix, brass fittings), ring manifolds, harness trunks and bundles of 2-5 braided cables on shared P-clamps with bracket legs, sensor branches and bosses, LRU boxes; B-nut joints at every module flange; connector mix steel / black / olive / 15% orange / 10% tagged. Routing and counts are invented, not copied from a real engine; production dressing only (no test-cell instrumentation) | density and tones from production F135 photos (board 05-07 Lakenheath, 10 SDD); joint rule so modules separate cleanly |
| Bypass case | external isogrid, triangle height 78 mm, rib 4.5 x 5.5 mm | SDD + AEDC photos show isogrid; cell size estimated |
| LiftFan blade counts | LF1 (upper) 24, LF2 (lower) 26, contra-rotating; 22 variable IGVs; 16 composite interstage vanes; 9 exit struts | counts not public |
| LiftFan heights | inlet top +1.11, rotors +1.12..+0.42, gearbox band +0.42..+0.07, lower duct +0.07..-0.31, vane box -0.31..exit (exit plane follows the belly, 4 mm inside, -0.687..-0.74) | interface.md v1.3 + L2 fit checks |
| LiftFan gearbox | hollow casting; input pinion on the shaft line, two crown gears (44 teeth) driving concentric shafts (inner to LF1, outer to LF2), bearings | spiral-bevel contra-rotating drive per the sources; geometry plausible |
| LiftFan exterior | 24 wide vertical slats on the lower duct, bands with bolt rows, vane box stiffener grid, 7 vanes spanning X | Udvar-Hazy photos |
| Clutch | housing ~0.45 dia x 0.32 long with ribs, hydraulic manifold on top, carbon plate pack inside, bolted flanges | DVIDS 8046535 photo (proportions estimated) |
| Drive shaft | 0.18 m tube with flexible disc couplings at both ends (bolted), on the 6.28 deg line | interface.md v1.3 |
| Spool directions | LP spin_dir -1, HP +1 (counter-rotating), LF1 +1 / LF2 -1 | F119 heritage; not confirmed public for the F135 |

## F. Hot section, 3BSM, nozzle and FX (L1·W2)
### 6.1 Text sources
| # | URL | What it gives | Licence |
|---|---|---|---|
| W2-T1 | https://www.codeonemagazine.com/f35_article.html?item_id=137 | Code One, "F-35B Lightning II Three-Bearing Swivel Nozzle" (2014): 3BSD moves through 95 deg, provides yaw control in hover "through the first swivel bearing"; axisymmetric nozzle; X-35 flew short STOVL nozzle flaps, longer LO flaps for F-35A/C | Lockheed Martin magazine, facts only |
| W2-T2 | https://web.archive.org/web/2010/http://www.ingenia.org.uk/ingenia/issues/issue20/hutchinson.pdf | Ingenia issue 20 (Rolls-Royce LiftSystem): 3BSM vectors through ~90 deg in ~2 s, "articulates laterally, providing yaw"; fueldraulic actuators (fuel at 3,500 psi); one actuator travels with the nozzle | Royal Academy of Engineering magazine, facts only |
| W2-T3 | https://web.archive.org/web/20131219000000/http://www.theengineer.co.uk/in-depth/rolls-royces-liftsystem-for-the-joint-strike-fighter/1008008.article | The Engineer 2011: 3BSM rotates 95 deg in under 2 s, up to 20,000 lb vertical thrust | facts only |
| W2-T4 | T2 (Wikipedia LiftSystem) | 3BSM 95 deg in 2.5 s, 18,000 lbf dry in lift mode, reheat only in horizontal attitude; yaw by yawing the 3BSM | CC BY-SA |
### 6.2 Facts used (sourced)
| Item | Value | Source |
|---|---|---|
| 3BSM segments / bearings | 3 / 3 | W2-T1, T2 |
| 3BSM range | 0 to 95 deg down in 2-2.5 s | T2, W2-T3 |
| Yaw | through the first (front) swivel bearing | W2-T1, W2-T2 |
| Afterburner | only in the straight-back position | T2 |
| Nozzle | axisymmetric, convergent-divergent, 15 overlapping flaps, sawtooth trailing edge | T1, W2-T1 |
| Augmentor | thick curved vanes with integrated fuel injectors (no separate spray bars) | T1 |
| Turbines | 1-stage HPT, 2-stage LPT; annular combustor | T1 |
### 6.3 Plausible design choices (P) by L1·W2
- 3BSM geometry: front bearing normal to the axis; two oblique bearings with cant 23.75 deg (= 95/4) so the duct folds 95 deg when the middle and rear bearings have turned 180 deg; bearing centres Y 11.80 / 12.17 / 12.78, nozzle flange 13.15, exit 13.80; duct outer radius 0.55. Exact kinematics in L1/notes_W2.md and interface.md section 4.
- Yaw range +-10 deg (not public).
- Nozzle: outer exit 0.86 m dry / 0.99 m AB; divergent exit 0.79/0.94; throat 0.74/0.86; 15 external, 15 convergent, 15 divergent flaps (real nozzle also has interflap seals).
- Hot section stations (interface v1.2): combustor 9.83-10.28, HPT 10.28-10.50, LPT 10.50-11.08 (incl. turbine exhaust case), augmentor 11.08-11.80.
- Counts (not public): 18 fuel nozzles, 32 HPT vanes, 64 HPT blades, 70 LPT-1 blades, 44 LPT-2 vanes, 76 LPT-2 blades, 12 turbine exhaust case struts, 20 augmentor vanes.
- HP and LP spools counter-rotate, no vane row between HPT and LPT-1 (F119 heritage; (P) for the F135).

## G. Render assets and credits
| Asset | Use | Licence / source |
|---|---|---|
| Poly Haven HDRIs (aircraft_workshop_01, studio_small_09, empty_warehouse_01, 2k; hangar_interior_2k.hdr in L1/assets/hdri) | reflections and indirect light in the engine set | CC0, polyhaven.com |
| Poly Haven concrete floor texture (hangar_concrete_floor, 2k: diffuse, normal (GL), roughness) | hangar floor mottling | CC0, polyhaven.com/a/hangar_concrete_floor |
| Hangar set (walls, doors, columns, lights) | shared engine/jet studio | built by the team (L2·W3, L1·W3 hangar_dress) |
| Engine materials MAT_ENG_* | all engine parts | procedural, built by L1·W3 (L1/parts/ENG_materials.blend); nozzle/3BSM materials by L1·W2 |
| Afterburner plume and engine FX | engine_working video, film | procedural, built by L1·W2 |
2026-12-21: after the restart the floor texture (diff, nor_gl, rough 2k) and hangar_interior_2k.hdr were downloaded again from polyhaven.com (same CC0 files) into L1/assets/tex/hangar_concrete_floor and L1/assets/hdri.
No third-party models, textures with logos or game assets were used.

## H. How the model is built
- Blender 5.3, metric, aircraft coordinates (1 BU = 1 m, Z up, nose to -Y, engine axis X = 0, Z = 0, flow +Y), stations in shared/interface.md.
- Cold section and lift system are generated by script (L1/tools/W1_build_cold.py, W1_build_liftfan.py, library W1_lib.py): surfaces of revolution for cases, airfoil blade rows with camber, twist and root fillets (neighbour clearance checked: 15-47 mm), external dressing routed per module with B-nut joints at the module flanges, joined per material and per quadrant for the cutaway.
- Hot section, 3BSM rig (closed-form bearing kinematics, simple-expression drivers) and nozzle by L1·W2 (L1/tools/W2_*.py).
- Exploded view: modules roll apart on floor rails, each on its own cradle (L1/tools/W1_build_exploded.py, W1_cradles.py). Engine envelope for the jet: shared/assets/engine_envelope.blend (W1_build_envelope.py).
- Resume 2026-12-21 (after the 01:07 stop and restore):
  - Parts regenerated from the recovered build scripts (L1_recovered, replayed from the session logs) and checked against the notes and the surviving shared assets: cold section v012, lift fan v012, hot section v013, nozzle v008 (= shared/assets), rig unchanged (interface.md section 4).
  - 3BSM duct material darker and heat-stained (nozzle part v009, L1/tools/L1_3bsm_duct_grime.py: duct colour ramp x0.42, soot mottling up to 60 %, roughness 0.45-0.68, metallic 0.8), after a review against the F-35B 3BSM photo (look/board 17). Look only, no geometry change.
  - Nozzle static ring and aft bolts sooty (N2 soot ring, nozzle v008).
  - engine_working scene: hangar floor, set, dressing and studio lights 0.30 m lower and the stand legs longer, so the swivelled nozzle (lowest point Z -1.501 m at 95 deg) clears the floor by 0.15 m. Scene only: engine, cameras and engine lights unchanged (L1/tools/w3/build_engine_working.py, last step).
  - Engine FX v011 (L1/parts/FX_engine_working_v011.blend): afterburner flame inside the augmentor with yellow-white roots on the vane lines and orange tongues with dark gaps; augmentor wall lights reduced so the flame carries the light.
  - Labelled stills: label texts as before; positions re-placed in post on dark background (L1/tools/W1_relayout_labels.py) and the accessory-gearbox dot set by a ray cast on the gearbox casing (W1_anchor_raycast.py). Every label text is sourced (section C) or names a part whose details are marked (P) in E/F.
