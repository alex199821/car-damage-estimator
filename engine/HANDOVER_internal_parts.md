# Handover: start here (2026-12-23)

For the AI that takes over. Outside damage is finished for now. **Your job: the parts under the metal, on the same 8 cars.**
Details and older numbers are in `NOTES_2026-12-22.md`. How to run things is in `README.md`.

## How to work with the owner

- **Ask before each new piece of work.** First say in two or three plain sentences what you will do, what it costs and what stays untouched. A general remark such as "let's improve the 8 cars" is not a yes to a specific idea.
- **Write very simply.** Short sentences, no car words where possible. Count in right, wrong and missed. No percentages from the AI, no severity, no repair costs.
- Say "the photos show it" or "the photos do not show it". Do not say "visible": the owner found it misleading.
- When something rests only on your own look at a photo, say so and send the picture. You can be wrong: two of our verdicts were (the Model S doors and a cracked Model S cover), and the owner corrected a third (the Forester hood).
- Paid runs: give the likely and the highest cost, and wait for a yes. The free parts need no Gemini.
- The 8 cars first. Do not keep saying that other cars may turn out differently: the owner knows.

## What the program does now

Per car, on Gemini Hydrogen, about $0.30:

1. Read the photos (`photos.py`).
2. List the damage, each part marked seen, likely or possible (`assessor.py`).
3. Guess what else is broken, only with a sign in a photo (`possible.py`).
4. Second look: cross out what the photos do not prove (`second_look.py`).
5. In code, free: a fired airbag brings the seat belts (`possible.with_belts`).
6. In code, free: two big warnings with the place, frame and wheels (`big_warnings.py`).

The reader gets the parts marked seen, the guesses that held, and the warnings. The first list's "likely" and "possible" parts stay in `assessment.json` and are not shown.

Steps 5 and 6 were tested on saved answers. The whole chain has not run in one go on a real car yet.

## What we did, in order

| Step | Result on the 8 cars |
|---|---|
| Second run of all 8 cars | The result repeats |
| Second look, now always on | Wrong parts 28 to 9, right parts 97 to 92 |
| Claude instead of Gemini, once | 104 right, 20 wrong. No clear winner, we stay with Gemini |
| Seat belt rule, now always on | 1 more right, no new wrong ones; belts right on all 5 cars with a fired airbag |
| 7 parts taken out of the reports (the owner) | 80 real parts became 73. Kept in `data/removed_report_parts.json` |
| Fair and unfair misses for outside and cabin | 2 fair, 6 unfair |
| Two big warnings, frame and wheels | Wheels right on 5 of 5 cars. Frame 3 right, 1 too strong, 1 missed. No false alarm |
| "What is missing?" (`missing.py`) | $0.82, 2 right, 2 wrong. The owner said: stays off |

## Where we stand

| 73 real parts | Real | Found | Half | Missed | Made up |
|---|---|---|---|---|---|
| Outside and cabin | 41 | 33 | 3 | 5 | 1 |
| **Under the metal** | **32** | **10** | **3** | **19** | **8** |
| Together | 73 | 43 | 6 | 24 | 9 |

- Data: `data/assessments_by_model/run2-belts/` (what the program said), `data/hand_check/run2-belts.json` (checked by hand), page `data/damage_report_belts.html`.
- The 2 fair misses outside: the Forester's left roof airbag and left rear door. Leave them: the owner has moved on to the parts under the metal.

## The 19 missed parts under the metal

"First list" says whether Gemini had suspected the part in step 2 and it then got lost. "Warning" says whether a big warning points at the right place.

| Car | Real damage | Kind | First list | Warning |
|---|---|---|---|---|
| Tiguan (118) | wheel sensor cable cut, rear | cable | no | no |
| Odyssey (188) | control arm bent, rear | wheel | the part next to it (trailing arm) | yes |
| Odyssey | suspension bolts bent, rear | wheel | no | yes |
| QX60 (197) | front subframe bent by a low hit | frame | no | yes |
| QX60 | frame rail end out of place, front | frame | **yes**, possible | yes |
| Pilot (249) | seat weight sensors | not crash damage | no | no |
| Pilot | brakes worn | not crash damage | no | no |
| Model S (253) | axle shaft boot torn, front right | wheel | no | yes |
| Model S | sensor on the strut broken off, front right | wheel | the part it sits on (strut) | yes |
| Model S | strut wiring, front right | wheel | no | yes |
| Model S | tie rod bent, front right | wheel | **yes**, possible | yes |
| Accord (262) | tie rod bent, right | wheel | no | not clear which wheel |
| Accord | steering knuckle bent, front right | wheel | no | no, it names the right rear wheel |
| Accord | seat weight sensors set up again | not crash damage | no | no |
| Forester (274) | front of the body pushed sideways | frame | the part next to it (front subframe) | no |
| Forester | gap in the body behind the panel | frame | no | no |
| Forester | rear panel pushed in | frame | no | no |
| Model 3 (355) | rear subframe pushed in about an inch | frame | the part next to it (rear suspension) | yes |
| Model 3 | wheels out of line | wheel | no | yes |

- 9 belong to a wheel, 6 to the frame, 1 is a cable, 3 are not crash damage. Warnings cover 10 of the 15 wheel and frame parts.
- In the hand check, no photo shows 18 of the 19 parts themselves. The Forester's rear panel is unclear.

**The 3 half right:** Model S steering knuckle (Gemini named the arm that tore out of it), Accord rear arms (only one of them named), Accord rear knuckle and strut (only the knuckle named).

**The 8 made up:** airbag computer (Tiguan, Forester), air vent (Odyssey), metal bar, A/C condenser and radiator (QX60), control arm and tie rod (Forester). "Made up" means that the report does not have it and no photo shows it. The video only suspects the Forester's control arm.

## Your next step

The owner wants the next AI to start on the parts under the metal. **Step 1 is free. Say what you will do, then do it.**

**Step 1 is done (2026-12-23): 14 fair (a sign in the photos, never the part itself), 2 unfair, 3 not crash damage.** Table in the notes under "Fair and unfair misses under the metal", picture `data/signs_under_the_metal.jpg`. The owner has not checked it yet. Go on with step 2. The task was:

**In the normal way since 2026-12-23: `workshop.py`**, yes or no before buying: Frame Straightening Machine, welder. Notes, "Yes or no before buying".

**Also run once (2026-12-23): `body_metal.py`**, welding, bench or nothing. No gain over the normal list. Result: notes, "Body metal".

**Built and tested after the owner's yes (2026-12-23): `behind_wheel.py`**, what usually breaks behind a hit wheel. Not in the normal way until the owner decides. Result: notes, "What usually breaks behind a hit wheel". Show the owner one car and one photo at a time.

**Step 1: the same fair and unfair count as for the outside.** For each of the 19 parts look at the car's photos (`data/cars/<car>/photos/`) and put it into one group:

1. The photos show the damage itself.
2. The photos show only a sign of it, such as a crooked wheel, a wheel too far back, an uneven gap or fluid on the ground.
3. The photos show nothing.
4. Not crash damage (the 3 above).

Groups 1 and 2 are fair misses, group 3 is unfair. Give the owner one small table, one picture with the signs you found, and the total. Change nothing in the program. Write the count into the notes.

**Step 2: propose one improvement and ask.** Ideas, none approved:

- **Free:** under each big warning, list every part that Gemini suspected at that corner, also the "possible" ones, as "check these". It would name the Model S tie rod and the QX60 frame rail. Test it on the saved answers and count right and wrong.
- **Free:** drop the rule that deletes guesses about small batteries (`second_look.rule`). It was wrong both times it was used, on the Model S. The owner was asked twice and has not answered.
- **Paid, the owner's own idea:** drawings of the inside of the two Teslas. The code is ready, the `drawings/` folders are empty, and the owner has to save the pictures by hand. Likely $0.40, at most $0.60. Read "Drawings of the car's inside" in the notes first: some drawings give the answer away.

**Already tried without a gain, do not suggest again:** visible and hidden damage asked separately, damage patterns from other cars, a check of four hidden systems (only its frame and wheel verdicts helped, and `big_warnings.py` replaces them), enlarged photos, one photo at a time, a collage, a longer prompt, a long list of everything that might be broken.

## Limits

- Never open `final_test_cars/`: it is the blind test.
- Do not run the first 5 cars (car_003, 007, 078, 176, 177). car_270 and car_273 are set aside.
- Do not change `report.json` without the owner's yes.
- Do not fetch photos from bid.cars.
- The hand checks count parts by their place in `report.json`. If a part is added or removed there, renumber every file in `data/hand_check/`.

## Waiting for the owner

- Take the small rear door dent out of the Model 3 report? No photo shows it.
- Correct the 7 mistakes in our own reports? They are listed in the notes under "Mistakes in our own reports".
- The two big warnings were built before the owner had clearly said yes. The owner was told and did not ask to remove them.
