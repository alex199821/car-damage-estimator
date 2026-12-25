# Handover: our own model for bent cars (2026-12-23)

> **Start with `HANDOVER_frame_bent.md` (2026-12-25): the goal, what worked, what did not.** This file is the long notebook behind it. Its older parts are out of date where they say that nothing is built. The goal is "is the frame bent, yes or no?", not buying advice: where this file says "buy", "don't buy" or "red", read "not damaged" and "damaged".

For the AI that takes over the training. **Nothing is built, downloaded or paid yet.** The photos do not exist yet either.
All numbers and the way here: `NOTES_2026-12-22.md`, from "Yes or no before buying" on. The other open work, the parts under the metal, has its own file: `HANDOVER_internal_parts.md`.

## New first step: an importer's signs, checked by Gemini (the owner's idea, 2026-12-23). Design only, nothing built, not tested

The owner's friend, a possible co-founder, works in car imports. He says 4 or 5 signs in the photos show a bent body, even on a car that looks fresh. The owner wants to give Gemini these signs with example photos before training a model. More examples are coming.

Signs so far (from the friend, not proven on our cars):
1. **No gap left between hood, fender, front door and rear door** on the hit side: the force went backwards through the body. Example: black RAV4, front hit. Claude's note: the fender is only bolted on, so fender against door is the weaker half; front door against rear door is the stronger one, because the door hangs on the body.
2. **The whole rear corner is pushed in.** Example: white RAV4, rear hit. Claude's note: the big white piece that hangs there is the plastic bumper, and the tailgate is bolted on. Ask the friend which spot tells him that the body is bent.
What was really found on these two cars is not known. Ask.

Design:
1. **Sign book**, a folder `data/frame_signs/`, one entry per sign: where to look, what healthy looks like, what bent looks like, strong or weak, example photos of bent AND of healthy cars that were hit just as hard. The friend decides, no code change needed to add a sign.
2. **Choose the photos:** the photo notes of the first request already say what each photo shows ("front left corner").
3. **One Gemini request:** sign book plus the car's photos. For every sign: there / not there / no photo shows it, the photo number, what it sees, the same place on the other side of the car. Gemini gives no overall verdict and no percentage.
4. **Code decides:** one strong sign, or two weak ones = "body bent: yes". Otherwise no. It feeds `workshop.py`.
5. **Report:** yes or no, which sign, which photo.

Rules for the test:
- An example photo never comes from a test car.
- The friend judges the photos of our cars first, without the answers: 17 cars. **For "is the body bent" 6 are yes, not 3:** car_202, 214, 274 (pulled on the machine), 188 (inner metal crumpled, cut out and welded), 197 (rail end, small), 083 (sill and both rear sides destroyed, rails straight). 11 are no, car_253 is unknown. The 3 are only the ones that needed the machine. If he cannot see it, Gemini will not either.
- Then Gemini on the same 17: found, missed, false alarms, against `body_metal.py` (same question without signs: missed the Forester). Estimate $1.50, at most $3. Ask first.
- **Do not push Gemini to find something.** It would call every wreck bent.
- **Photo size may matter here:** in a 640 x 480 photo of a whole car a door gap is thinner than one pixel. Most of ours are 640 x 480, the Jeep is 1280 x 960. Larger photos did not help for the parts list; for gaps this is not tested.
- **Jev is an option after all (corrected 2026-12-23, read in docs.typesafe.ai: images, models).** It cannot be trained, but example pictures can go into every question (`criteria`, for yes and for no), so the sign book fits: one yes/no question per sign. It gives no reason, only a number and, since 1.14, a box in the picture. The maker says that images are not ready for production; a special header switches them on. PNG or JPEG, 280 to 1568 pixels a side, 64k tokens a request. $0.042 per 1M input tokens: a few cents for all 17 cars. Needs an account and a key, which the owner makes. No accuracy on photos is published, and nobody compared it with Gemini on cars.
- **So keep the checker exchangeable:** same sign book, same rules in code, Gemini or Jev in the middle. Test both on the same 17 cars. Claude's guess: Gemini sees more, because the signs need a comparison across several photos. Not measured. The number from Jev is used only for a fixed cut-off and never shown (the owner wants no AI percentages).
- `visual-jev` (Anderson, on Qwen3-VL) is another project, not from Jev's maker: 3 stars, work of two days in September 2026, no results given. Leave it.

**How many bent cars we have (2026-12-23, word search in the reports, locked cars as totals only):** 19 of 56 learning cars and 16 of 55 locked cars have bent skeleton metal, 35 of 111. By kind: 15 pickups, 7 sports cars, 7 SUVs or vans, 6 sedans. Another 8 and 10 have only a damaged outer welded panel or sill. Of the 19 learning cars 6 have photos on this Mac. The next ones worth saving: car_105 Civic Type R, car_120 Civic Sport (rollover), car_205 Model Y.

**The questions (2026-12-23):** the owner asked for Claude's own signs first instead of the friend's. Draft with 10 questions plus one proposed (roof and posts): `data/frame_signs/questions_draft.md`. The owner said yes to all 11, all together in one request (2026-12-23). Built in `src/damage_estimator/frame_signs.py`, questions in `data/frame_signs/questions.json`, photos only, no listing. **Run once on the 21 cars on Hydrogen (2026-12-23, $1.45, results in `data/frame_signs/results/`, free recount with `--score`): bent cars found 5 of 10, straight cars right 9 of 11, together 14 of 21. Always saying "not bent" gives 11.**
- Found, each at the real place: car_105, 120, 188, 202, 205. Of the 4 test cars pulled on the machine 2 were found (105, 202), 2 missed (214, 274). When it says "not bent" (14 cars), 5 are bent all the same: not good enough for a buyer.
- What it finds is crushed metal that lies open in the photo. **Questions 1, 2, 3, 6 and 8 (door gap, door height, shifted, sill, fender against door) never got a yes on any car.** The friend's kind of sign has not worked once so far.
- Missed, by Claude's own look at the photos (can be wrong): car_083 (both rear side panels smashed: no question asks about a rear side panel that was hit directly, a hole in the questions); car_214 (photo 5: the metal bumper, bolted to the frame, sits clearly off the middle, Gemini wrote "centered"; marked picture `data/frame_signs/jeep_bumper_marked.jpg`); car_516 (photo 7 seems to show twisted metal in the right front corner, Gemini wrote "straight"); car_274 and car_197 (Claude cannot see the bend in the photos either).
- False alarms: car_118 and car_355, the two close calls noted before the run. Gemini describes bent metal that really is there; the reports call it a small job and the frame fine.
- **Same test on Carbon (the owner's wish, 2026-12-24, $2.97 plus a few requests that ran into the time limit; results in `data/frame_signs/results-gemini-4-carbon/`, recount with `--score --model google_genai:gemini-4-carbon`): bent found 5 of 10, straight right 7 of 11, together 12 of 21. No better than Hydrogen at twice the price.** 206 of 231 single answers are the same. Both miss the same four: car_197, 214, 274, 516. Carbon found car_083 (at the crushed lower post behind the door, next to what the report names) and lost car_202. A car counts as bent if either says so: 6 of 10 and 7 of 11.
- Carbon's two extra false alarms: car_003 (dented sill; the report itself suspects a replaced "sill or running board" and has the cab corner slightly pushed in, so this car may be a third close call, noticed only after the runs) and car_007 (a bent rail above the wheel; the video says nothing of it).
- Question 8 (fender against door, the friend's sign) got its first yes on Carbon: car_105 and car_120, both really bent, and car_007, not bent. Questions 1 and 3 still never.
- On the Jeep (car_214) Carbon did see that the steel bumper hangs lower on one side, but wrote it off as "only the bumper". Our own "Not enough: only the plastic bumper hangs to one side" invites that. On a car with a separate frame the bumper sits on the frame: the question should say so.
- **Why bent cars were missed, and better questions (2026-12-24):** `data/frame_signs/questions_2_draft.md` (to read) and `questions_2.json` (for the program, `--questions data/frame_signs/questions_2.json`). 14 questions: 8 word for word as before, 3 changed (metal bumper bar instead of "shifted", inner metal at the front, gaps around hood and tailgate), 3 new (rear side panel, marks drawn by hand, front corner pushed back).
  - Causes: Jeep, our own question told Gemini to ignore the bumper; Audi, no question about the rear side panels; Mustang, the metal hides behind other parts; Forester, Gemini wrote "straight" about the right place (photos only 640 x 480); QX60, too small, no photo shows it. Four of the five were hit at the front.
  - Small trial, only the six changed and new questions, 12 cars, Hydrogen, one run, $0.75, in `data/frame_signs/trial_2026-12-24/`: bent found 5 of 6 (first list on the same cars: 1), straight right 4 of 6 (first list: 4). Wrong: car_007 (photos show a bent strip that the video never mentions) and car_355 (rear side panel crushed and replaced, frame fine).
  - **The questions were written after seeing these cars, so this is no proof.** Only new cars can prove them.
  - **All 14 on Flash-Lite (the owner's wish, 2026-12-24, $0.16 for 21 cars; `data/frame_signs/results-questions_2-gemini-3.5-flash-lite/`): bent found 8 of 10, straight right 6 of 11, together 14 of 21. Not good enough.** It says "bent" to almost every crashed car: of the 6 straight cars that look crashed (003, 007, 118, 176, 177, 355) only 007 was right. The other 5 straight cars (078, 249, 262, 270, 273) look whole in the photos and are right with every model. Calling every crashed car bent would give 15 of 21. **So always count the straight cars that look crashed on their own.** Hydrogen gets 4 of those 6 with either list.
  - Price of `gemini-3.5-flash-lite`: $0.30 in, $2.50 out per 1M tokens (Google's price page, 2026-12-24).
  - **All 14 on Hydrogen (2026-12-24, $1.52 for 21 cars; `data/frame_signs/results-questions_2-gemini-4-hydrogen/`): bent found 9 of 10, straight right 9 of 11, together 18 of 21. The best result so far.** Straight cars that look crashed: 4 of 6. Missed: car_197 (tiny bend). Wrong: car_118 and car_355, the two close calls noted before the first run; both really have crushed metal at a rear corner. Weak spots: car_274 rests only on the pink lines, car_214 on one yes, and the two runs name different sides for it. One run, on cars the questions were written for. **Use Hydrogen for the new cars.**
- **Fair test on 20 new cars (owner, 2026-12-24, 01:30; this replaces "old 21 cars to perfection first"):** 10 bent cars from the owner against 10 straight learning cars that no run has used. Hydrogen, the 15 questions of `data/frame_signs/questions_3.json` unchanged, question 7 strong. Likely $1.50, at most $2.50; not run, wait for the owner's yes. Do not look at the photos to change the questions before the run.
  - **Straight, 10:** car_090 (F-250), 126 (Jeep Wrangler), 235 (Range Rover), 241 (Infiniti Q50), 251 (Acura TLX), 254 (Model X), 256 (Volvo XC90), 264 (Civic 2024), 269 (Civic 2025), 276 (Tundra). Chosen from the reports and the saved video texts: whole repair shown, no welder or frame shop for the body. They are the most damaged straight cars we have; 256 has a dent in the rear side panel on purpose. Car_090 was rechecked on the owner's question (all 4 video texts read for frame, welding, pulling, pillars): no body welding and no machine anywhere. The door pillar was looked at with the door open, "no damage anywhere" (nchQ7x8vxLs 12:57); a dent man pushed out the bed side (jj-NUmEADBs 1:50); the cracked door was swapped, not welded; "good alignment", drives smooth (nchQ7x8vxLs 18:51); gaps fine at the end (dAQJrHAZ6l8 13:22). One doubt stays: the insurer put a mark on a frame rail, "you need to cut it or change it", the man calls it "a little scuffed" and leaves it (nchQ7x8vxLs 2:55). Nobody measured the frame. The same insurer also marked the nearly fine hood. The owner did not want the Porsche 911 (car_175); car_241 took its place (hit from below, looks whole outside, so an easy one). Do not use car_080 (Kia K4) as straight: the man says the front looks twisted and pushed over and "going to have to be pulled over" (bhpcyWUc94I 7:00 to 7:41, 1H0pEbnmgAE 14:49 to 16:25), and the video ends before the repair. The owner saves the photos by hand from the bid.cars links in `listing.json`.
  - **Bent, 7 of 10 so far**, in `~/Downloads`, saved 00:37 to 00:41, none of them in our two lists (compared by VIN only): Sonata 2015, Kia Niro 2023, RAV4 2025, RAV4 2026, Prius 2016, Camry 2020, Ford Fusion 2016. Open: how the owner knows that they are bent, and whether a RAV4 is one of the co-founder's two example cars.
  - **The straight list above is no real test (the owner saw the photos, 2026-12-24):** except car_090 (F-250) and car_254 (blue Model X) the cars look whole from outside. Claude had chosen them from the repair lists without seeing photos. Do not run them as the proof. Needed: about 8 normal cars that look badly crashed but are straight.
  - **Our own material has none left (searched for free the same night):** 952 unused video texts and the 40 turned-down cars with a VIN. Those that first looked right fell out: VW Golf R 2025 (WVWKB7CD8SW250693, "the chassis leg had some damage that needed to be repaired", Pe1UiiUptGY 0:50), Audi RS3 2024 (WUAG4DGY9RA907040, "major damage to the chassis", iDC2Y7AzM9M 0:15), Subaru STI 2020 (JF1VA2E61L9814031, went to a frame shop, r85IvEESCAc 4:44). These three could serve as extra BENT cars. Two Teslas (-dp1fml6rEg, 6_evXDWnKxM) have no VIN, and the first had a front corner hammered out.
  - **Where to get them (proposed):** the co-founder: cars that looked badly hit in the auction photos and needed no welder and no machine; or Copart UK, category N (an assessor saw the car and found no structural damage), front or side crashes only; Copart's permission is still open there.
  - **Bent, 10 of 10 in `~/Downloads`** if the three saved at 01:37 to 01:40 belong to them: BMW 3 Series 2026, Mercedes A-Class 2021, Santa Fe 2018.
- **RESULT OF THE FAIR TEST (2026-12-24, Hydrogen, 15 questions unchanged, 22 cars, $1.56): bent found 4 of 10, straight right 10 of 12, together 14 of 22.** Always answering "straight" gives 12 of 22, so the questions add little on new cars. Gemini called 6 cars bent (4 right by the owner's folders) and 16 straight (6 of them wrong).
  - Cars: `data/frame_signs/new_cars_2026-12-24/` (photos copied from the owner's two Downloads folders, `answers.json` written BEFORE the run with the doubts). 10 bent from bid.cars; straight: F-250, blue Model X and 10 Copart UK cars, category N by the owner's plan. Score: `frame_signs --score --questions data/frame_signs/questions_3.json --model google_genai:gemini-4-hydrogen --truth data/frame_signs/new_cars_2026-12-24/answers.json`. Results: `results-questions_3-gemini-4-hydrogen/`.
  - Found: Ford Fusion, Santa Fe, RAV4 2025 (inner metal at the front, question 5) and RAV4 2026 (only through green pen lines on the door post, question 10; its left doors are pushed in deep, which is the co-founder's door sign that we do not ask).
  - **Missed: Sonata, Prius, Camry, Mercedes A-Class, Kia Niro, BMW 3.** Claude's own look at all their photos: the BMW shows only scratches and a light crease behind the left rear wheel; Prius and Camry a hit front with everything behind it closed or straight; Sonata, Niro and Mercedes an open front where nothing looks clearly bent. So either the photos do not show it or the label is wrong. **How the owner knows that these 10 are bent was asked four times and is not answered.**
  - False alarms: Kia XCeed (two weak signs, 12 and 13, front left corner pushed in) and Ford Galaxy (7 and 8: right rear side crushed and torn). The Galaxy doubt was written down before the run: category N does not mean that no welder is needed, so by the rule "welder or machine" Gemini would be right there (11 of 12).
  - Mercedes A-Class (UK) photo 10 was left out because of a big circled N on the windshield.
  - **With the collage added (`--collage`, owner's idea, same day, $1.76): bent 5 of 10, straight 10 of 12.** One car more, the Mercedes A-Class, through two weak signs. Asked again (8 requests, $0.68, `results-questions_3-gemini-4-hydrogen-again/`): the Mercedes was called straight in both repeats with the collage and both without, so that was chance. No real gain; off by default.
  - **The answers move between runs:** the Fusion was bent in 3 of 4 runs, the RAV4 2025 in 4 of 4, but question 5 (inner metal, strong) said yes for them only in the first run; after that only the weak signs 12 and 13 carried them. Santa Fe and RAV4 2026 were found in both runs. The false alarms XCeed and Galaxy came in both runs.
  - Claude's own look at the 4 found cars: Santa Fe clearly crushed and crooked at the front; RAV4 2026 doors pushed in deep and green pen lines on the post; RAV4 2025 red metal at the left front corner looks crumpled; Fusion front hard hit, but the bent inner strip Gemini named in photo 11 is not clear.
  - These 22 cars are now seen: they cannot prove a next list of questions.
- **Going through the 6 missed cars one by one with the owner (24 Dec 2026, free, Claude's own look).** Questions saved for the co-founder; not yet in the 10:00 reminder:
  - **Hyundai Sonata 2015** (owner: "i need friend for this one"). Nothing looks bent in the 8 photos; the front bar is level. The two long beams behind the bar are hidden, but Gemini wrote that they look straight (question 5 "no" instead of "no photo shows it"). A thin blue-green line is drawn around the torn front edge of the hood; Gemini did not mention it. File number 8 was missing in the owner's folder. Pictures to send: `new_cars_2026-12-24/cars/us_2015_hyundai_sonata/photos/`, the ones ending in -7 and -9. Ask him also what hand-drawn lines mean.
  - Hand-drawn lines in our 43 cars, by Gemini's answers: on parts that can be unscrewed on bent and straight cars alike; on fixed metal only on 2 (Forester, RAV4 2026), both bent. A web search found no source for their meaning.
  - **Toyota Prius 2016:** hood badly folded, bumper still mostly whole. Bar, beams and inner metal are hidden in all 11 photos; Gemini said so honestly (3, 5, 7, 15 "no photo shows it"), one weak sign (13). The rule turned that into "straight". A hidden front bar alone is no sign: hidden on 8 of the 22 cars, 4 bent and 4 straight.
  - **Idea: "crushed hood" as a new sign (free, judged by Claude's own eye on all 43 cars, NOT asked of Gemini).** Rule fixed before looking: sharp folds or crushed metal over at least a third of the hood; an open hood, a bent edge or small dents do not count. Clearly crushed: 4 cars (Civic Type R 105, Fusion, Prius, Santa Fe), all bent, no straight car. Effect: only the Prius changes, 4 of 10 becomes 5 of 10 on the new cars, straight stays 10 of 12; old 21 cars unchanged; the same as a strong or a weak sign. If half-crushed hoods also counted (Mustang 516, US Mercedes, CR-V 176, Corolla 177, Peugeot): as a strong sign 3 straight cars turn wrong (CR-V, Corolla, Peugeot) and 1 more bent one is found (Mercedes); as a weak sign 1 turns wrong (Corolla). So: weak sign, strict wording. The idea came from the Prius, so this is no proof. Next: finish the 6 cars, then test all new questions with Gemini in one run (about $1.30 for one question on 43 cars).
  - **Added as question 16 on the owner's word (24 Dec 2026, "add this as new rule"):** `data/frame_signs/questions_4.json` = the 15 unchanged + `crushed_hood`, weak, strict wording. `questions_3.json` stays as it was tested. Not yet asked of Gemini. Watch out: all 4 crushed hoods also have uneven gaps (question 13), so in practice a crushed hood will nearly always end as "bent"; the Corolla (177) already has question 13, so a too generous yes there would turn a straight car wrong.
  - **Torn and cracked metal added on the owner's yes (24 Dec 2026):** `data/frame_signs/questions_5.json` = `questions_4.json` with "torn, cracked" in questions 5, 6 and 7, nothing else changed. **Use this one from now on.** Not yet asked of Gemini; test it together with question 16 in one run. Reason: UK category S means the skeleton is damaged, which can be torn or crushed and not only bent, so S = "needs a welder or the Frame Straightening Machine". Question 8 (rear side panel) can rightly say yes on an N car, because that panel is welded on but not counted as skeleton: count such N cars separately (maybe the Ford Galaxy).
  - **The words "clean title" in a copart.co.uk link mean nothing (owner: all S and N cars have them).** Go only by the letter S or N on the car's page. Cars without S or N ("Used", U) have no answer: leave them out.
  - **Toyota Camry 2020:** front bumper broken, hood sits higher on the right side (Gemini saw it, question 13, one weak sign). Metal under the open hood looks straight to Claude and Gemini; the front bar and the beams are hidden behind the bumper (3, 7, 15 "no photo shows it"). The hood is not crushed, so question 16 does not help. The right rear wheel is a plain steel spare: something may have hit that wheel, but that is no sign for a bent body.
- **Reminder set (24 Dec 2026, 10:00):** the scheduled task `ask-cofounder-tiguan` reminds the owner to send the co-founder the Tiguan question with `data/frame_signs/tiguan_video_corner.webp` and `tiguan_right_rear_corner.jpg`.
- **New test cars (the owner's decision, 2026-12-24):** the owner adds cars without damage reports, only for this question, in two folders: frame damaged and not frame damaged. The folder is the right answer, so it must come from someone who saw the real car, not from a look at the photos. One folder per car, named after the lot number, to check it against the locked cars in code. To do then: let `frame_signs.py` read a folder with photos only (today it needs a `listing.json`), freeze the 14 questions, give the likely and the highest price, and wait for a yes.
- The 9 bent learning cars without photos are no help: 7 pickups (087, 121, 206, 207, 281, 283, 517) and 2 sports cars (122, 372).
  - The Forester is found only through pink lines that somebody drew on the metal (`data/frame_signs/forester_pink_lines.jpg`). No source found for what such lines mean: ask the owner's friend.
- **More signs from the friend (two chat screenshots in Georgian, 2026-12-24, translated by Claude). The owner wants only the bent-body ones for now:**
  - **New: the inner metal shows through the door** ("თუ კარზე გამოკვეთილი აქვს შიდა რკინები"): then the post ("სტოიკა") very likely has to be straightened or cut out. None of our 14 questions asks this. Proposed as question 16, strong, waits for the owner's yes: "Inner metal showing through a door. Is a door pushed in so deep that the bars inside it show through its outer skin?" Not enough: a shallow dent, scratches, the door's own design lines. Only car_083 and car_003 of the 21 were hit in the doors, and neither is a clear example, so the old cars cannot test it: the new cars need side hits.
  - **New: "ბალკა" badly folded means the car has to be pulled; a small fold is nothing to worry about.** "ბალკა" is the metal bar behind the bumper (confirmed by the owner, 2026-12-24). **The owner decided (2026-12-24): a weak question, counts only with a second sign.** Added as question 15 in `data/frame_signs/questions_3.json` (the 14 of `questions_2.json` unchanged, plus this one). **Asked on its own on the 16 crashed cars (Hydrogen, 2026-12-24, $0.49; `data/frame_signs/results-question_15-gemini-4-hydrogen/`): yes on 2, car_105 and car_205, both bent; no on 8; bar not in the photos on 6 (003, 007, 118, 120, 188, 355). No false alarm, but only 2 straight cars show the bar (176, 177), so that is hardly tested.** Claude looked at the doubtful "no" answers (083, 177, 274, 516) and agrees. Worked out on paper with the 14-question run the total stays 18 of 21, because both cars already had a strong sign. All 15 in one request: not run. It asks about the shape, not "how much": sharp fold, V or S, torn, or touching the radiator, against one smooth curve. Picture for the friend: `data/frame_signs/bumper_bar_small_and_big_fold.jpg` (car_176 straight, car_105 bent). car_205 (bent) also has a sharp kink in the rear bar. Risk: a straight car with a hard front hit may get this and question 13 together, and two weak signs count as bent.
  - Already there: gaps should be about the same everywhere (questions 1, 11, 13).
  - For later, not bent body: flat tire or bent rim points to undercarriage damage; with undercarriage damage airbags may be open and fluids drained while the outside looks whole; on a flooded car the water level may be marked.
- **The 3 mistakes taken apart (2026-12-24, free; owner: old 21 cars to perfection before new cars).** The list "bent / straight" mixes two rules:
  - car_355 (Model 3) counts as straight because "the frame is perfect", but the frame shop cut the rear side panel out and put a new one on (9d02nn9kvO4 2:17, 2:34; 3V6qh7n8fAc 0:15, 1:46). car_188 had the same kind of work and counts as bent.
  - car_197 (QX60) counts as bent, but the man squeezed the rail end "just a little bit" himself, no welder, no machine (PXqQPj0wWh0 3:50). The photos do not show it (Claude's own look).
  - car_118 (Tiguan) is a real false alarm: the inner metal at the corner is creased, he straightened the corner himself "as best as I could", but the thick inner part (about three layers of steel) he could not straighten and left it (bJHSt4kqJDk 7:36 to 8:03). No welder, no machine. So a close call. It rests on question 7 alone, and all four earlier full runs (both lists, three models) said yes there: Gemini sees a real crease. Picture: `data/frame_signs/tiguan_right_rear_corner.jpg` (photo 4, brightened). **Corrected the same day: Claude had first circled the left corner (photo 6). The owner's screenshot fits the right one: corner left of the opening, bracket right of it, and photo 4 shows a loose wire there (the video says the hit cut the wires). Not certain: photo 4 is dark and another car hides the lower edge. Hydrogen named the LEFT corner, so its yes may rest on the wrong spot; Carbon and Flash-Lite named the right one.** **The owner's screenshot from the video (the cable work, about 8:00, so after he had straightened it) shows the lower corner still crumpled, with torn layers of steel. That is more than the "small crease" Claude first described.** He did it himself, but that says what he chose, not what the car needed. Claude now leans to "bent"; the co-founder should decide from the picture, because that label would also make our score look better. Until then question 7 stays strong.
  - car_205 (Model Y) is not known: the video ends before the repair (AfqiXtR-NEk 11:40).
  - **Proposed rule, waits for the owner's yes: "yes" = the car needs a welder or the Frame Straightening Machine, even if the man in the video skipped it.** Then yes = 083, 105, 120, 188, 202, 214, 274, 355, 516; no = 003, 007, 078, 118, 176, 177, 197, 249, 262, 270, 273; not counted = 205, 253. The saved Hydrogen answers would score 9 of 9 and 10 of 11. Caution: this changes the answer key after the results were seen. `body_metal_truth.json` is not changed.
  - With question 7 as small evidence the Tiguan would be right too and no other car changes, but that fits one car. No longer recommended since the owner's screenshot.
  - Weak even when right: car_274 (Forester) rests only on the pink lines (question 10). In photo 2 the light strip above the open wheel area looks wavy to Claude, Gemini calls it straight. car_214 (Jeep) rests on question 3 alone, but there the photo clearly shows the bumper shifted to one side (photo 5).
  - All this is one run. Next: run the 15 questions twice on the 21 cars to see whether the answers stay the same.
- **What hand-drawn lines mean, a hint (2026-12-24):** on car_253 (Model S) blue lines and crosses go around the damaged panels, and the parts are listed on the windshield in the same color ("Bumper, Doors, Qtr"). So such lines seem to mean "damage here", not "bent". Question 10 may give false alarms.
- Older idea: the place-and-gap questions (1, 2, 3, 8) in a request of their own with example photos from the friend, bent and not bent. A question 12 for a rear side panel that was hit would turn car_083 right, but it is written after seeing the answer, so new cars must prove it. The right answers for the 21 test cars (10 bent, 11 not) are in `data/hand_check/body_metal_truth.json` under `body_bent`, written before any run.

## The goal in one sentence

Auction photos in, one answer out: **does this car need the Frame Straightening Machine, yes or no**, before the buyer orders it. The waiting lines in Georgia are months long.

## Why our own model

The program (Gemini, `workshop.py`) cannot answer this today:

| | Needed it | Found | False alarms |
|---|---|---|---|
| Frame Straightening Machine | 3 cars (car_274 Forester, car_214 Jeep, car_202 Ford) | **0** | 0 |
| Welder | 5 cars | 3 | 0 |

Counted on 18 cars with photos; car_253 (Model S) is not counted for the machine, because nobody says what the frame shop did. A program that always says NO gets the same result for the machine. **The report still prints "Frame Straightening Machine: NO". That NO means nothing.** Claude suggested replacing it; the owner has not decided. Do not change it on your own.

Tried or checked, no use: a crooked wheel as a sign, a broken radiator plate as a sign, a separate Gemini question (`body_metal.py`), the insurer's repair estimate, history reports. A paid look from below before the sale: the owner refused it, not worth it for clients. Jev (a ready yes/no model): offered, not chosen.

## What the owner decided

- The owner gets the photos and the marks. Then we train our own model.
- The owner looks at Copart UK first, then asks for permission.
- No expensive server. It must run without a GPU.

## Waiting for the owner

1. **Photos with marks**, and the right to train on them.
2. **What the model should answer** (see "The marks" below). Ask before training.
3. **A yes to download** DINOv2 and PyTorch, roughly 500 MB together. Asked on 2026-12-23, not answered.

## The marks: the most important part

One mark per car is enough. Nobody has to draw on photos. The mark must come from someone who checked the real car.

**British auctions** (Copart UK, IAA UK) carry such a mark from the insurer:
- **S**: repairable, structure damaged. **N**: repairable, structure not damaged.
- Parts that can lead to S, by [Autocar](https://www.autocar.co.uk/node/102318): sill, A and B pillar, front and rear chassis leg, front inner and upper wing support, wheel housing extension.

**S is not the same as "needed the machine".** A crushed sill can be cut out and welded without any pulling. A model trained on S and N answers "is the skeleton damaged?", not "does it need the machine?". Tell the owner this in plain words and let them choose:
- answer "skeleton damaged: yes or no" (fits the marks), or
- find cars where someone wrote down that they were pulled (fits the question, much harder to get).

Not checked: the insurers' own rules for S and N (the ABI document refused to load), and whether the mark was given from the real car or from photos. If it came from photos, the model only learns to copy that guess. Ask Copart UK.

**Being on the machine is not being straightened.** The Audi (car_083) was held on it only for welding. The Accord (car_262) was in a frame shop, and only a part was replaced. Both fooled us once.

## Has anyone done this before? (searched 2026-12-23)

**No published model found that says "frame bent: yes or no" from photos.** The closest:
- [From Wrecks to Wisdom](https://arxiv.org/abs/2609.39486) (September 2026): photos of US government crash cases, 15,200 to learn, 1,150 to test. Side of the hit right in 92 of 100, how deep the damage goes in 54 of 100. The bent frame is not among its questions.
- [Crash facts from photos](https://journals.flvc.org/FLAIRS/article/view/130629): 310 photos, place of the hit right in 92 of 100.
- [DINOv2 for repair cost](https://nhsjs.com/2026/self-supervised-dinov2-versus-supervised-cnns-for-insurance-claim-cost-prediction/): the method we plan, one photo per car, 1,337 photos, student journal. Better than the older models, but it explained only about 12 of 100 parts of the cost differences. **A warning: our guess of 7 of 10 may be too hopeful.**
- Patents without any result numbers: AIG, a US insurer ([US11144889](https://patents.google.com/patent/US11144889B2/en)), guesses inside damage from outside damage with thousands of old claims; Alpha AI, Hong Kong ([US12614268](https://patents.google.com/patent/US12614268B2/en)), builds a skeleton of the car from photos.
- vinassessment.com sells auction photos with a license for training. No mark for a bent frame, and it does not say where its rights come from.

## US government crash photos (CISS): maybe the best source

**Counted on 2026-12-24 (official tables 2024 and 2025, free, no photos downloaded).** The list is `data/frame_signs/us_government_cars/cars_2024_2025.csv` (6,290 cars and SUVs from 2015 on, fully inspected, one line per car).
- **`ENDSHIFT` still exists in 2024 and 2025. Yes on 229 of these cars, 109 of them makes the owner wants** (Corolla 15, Camry 9, RAV4 9, Elantra 8 and so on). Mostly front hits. No on 6,005, unknown on 56. Tables go back to 2016, not counted yet.
- **"No" does not mean straight.** 2,149 of the "no" cars are damaged deep (depth 3 or more of 9) and 693 have a damaged roof post. The manual says only "the impact resulted in the shifting of the end structure", no size given. Careful choice for straight cars: one hit, depth 1, no roof post damaged; that leaves 508 cars of the wanted makes. Even they are "probably straight", nobody wrote "straight".
- **Photos:** opened one case in the built-in browser (250001460, Camry 2022, front shifted): 115 photos of the car, sorted by side, bumper off in several, plates blacked out. Search by case number at https://crashviewer.nhtsa.dot.gov/ciss. The "Download Case Files" button works in the built-in browser (tried once with the owner's yes): one zip, 147 files, 234 MB, about 1 minute, saved as `~/Downloads/1-56-2025-025-02.zip`. Photos are about 4,000 pixels wide, in one folder per side; 35 show the outside. Leave out the tire close-ups, and shrink the rest before use. By Claude's eye the front bar of this Camry sits off to one side.
- **Click list for the owner (24 Dec):** `data/frame_signs/us_government_cars/cars_to_save.html` (made by `make_list.py`): 109 pushed cars, each with a light hit on the same side, same model where possible; the first 10 + 10 are matched in model and side. Direct address of a case: `https://crashviewer.nhtsa.dot.gov/ciss/details/<case id>/crash-summary-document`, then "Download Case Files". About 230 MB a car; the Mac had 37 GB free, so do not save all 218.
- **Rules:** NHTSA's [terms of use](https://www.nhtsa.gov/about-nhtsa/terms-use) say information on the site "may be distributed or copied". The case photos are not named there, so a short mail to NHTSACrashDataSupport@dot.gov is still wise before using them in a product.
- **The photo site refuses programs (403), the table server does not.** So no automatic photo loading: a person clicks, or we ask NHTSA for a bulk copy.
- Some photos show a measuring stick in front of the car, and may be on bent and straight cars alike. Check this before training, or a model learns the stick.

**96 Copart UK cars arrived (owner, 2026-12-24, 05:12):** `cars_with_structural_damage/` (51, S) and `cars_without_structural_damage/` (45, N), 1,383 photos, 12 to 23 per car, none broken. 93 usable: two N cars were in the first test, one Corolla has the photos of another. Split by chance into practice (26 S, 21 N) and locked (25 S, 21 N): `data/frame_signs/uk_cars_2026-12-24/split.json`. **Never look at the locked cars closely or tune on them** (Claude saw them once as small mixed pictures without the answer, to check that photos and names fit). The N cars are really crashed this time; a few S cars show almost nothing from outside. The letters come from the owner's search filter; Claude did not check them. The photos were loaded by the owner's own program (`copart_parse/`), without Copart's written yes: get it before training or a product uses them.

**Result on the 47 practice cars (2026-12-24, `questions_5.json`, Hydrogen, $4.02): S found 10 of 26, N right 15 of 21, together 25 of 47. Always saying S would give 26. So the list of questions is no better than guessing.** With the first fair test: 39 of 69. The answers were written down before the run (`uk_cars_2026-12-24/answers.json`), results in `results-questions_5-gemini-4-hydrogen/`.
- When it said bent it was right 10 of 16 times, when it said fine 15 of 31 times.
- Questions 1, 2, 4 and 6 got no yes on any of the 47 cars. The full signs gave 4 S and 4 N cars. Only the half sign 13 (uneven gaps) differs a little: yes on 14 of 26 S and 5 of 21 N. The new question 16: 4 S, 1 N.
- **Counting in another way does not save it:** "any one sign is enough" gives 31 of 47 here, but 13 of 22 on the first fair test (today's rule 14).
- 9 of the 16 missed S cars got no sign at all. Two reasons, by Claude's eye: Gemini misses damage that the photos show (Citroen C4 79182136: metal in front of the rear wheel torn and folded, Gemini wrote "scrapes and a shallow dent" and "the sill is hidden"), and on others the photos show nothing wrong (Kia Sportage 79875026 and Jeep Renegade 77574866: front open, both beam ends look straight, still S).
- N does not mean that no hard metal is hit: Peugeot 208 80907396 has a pushed-in roof corner, still N. Yard workers write with pens on UK cars, so question 10 is weak there (Mercedes CLA 78815506, purple marks, N).
- "CAT B" on the Fiat Tipo's windshield (photos 2 and 14) and a circled N on the Mercedes A-Class 69847216 (photos 2 and 13) were covered with a grey box in the test copies. **Check the locked cars for such writing before their test.**
- **Why 6 N cars were called bent (looked at by Claude, 2026-12-24):** Gemini mostly saw the damage rightly; our questions count the wrong parts. Blue Peugeot 208 (77514856): bumper bar kinked, bolted on. Red Corolla (77684706): hood crushed and its gap uneven, bolted on (question 16 tipped it; it also brought two S cars). Black Focus (80314446): fender and gap, bolted on. Audi Q3 (79886566): fender, headlight and hood, plus a full yes on question 5 for a red strip next to the headlight, unclear if inner metal. White Mercedes CLA (78815506): purple pen marks from the yard, no damage there. Red Peugeot 208 (80907396): the roof corner is really pushed in, still N. **Questions 3 and 11 to 16 ask about parts that are screwed on. They show a hard hit, and hard hits happen to S and N cars alike.** Counting only welded metal (questions 5 to 9) is no way out: 3 of 26 S, 19 of 21 N.
- **Advice: stop adding questions.** The direct question below does better.

**Direct question "Would an insurance inspector give this car S or N, and why?" on the same 47 cars (owner's yes, 2026-12-24; `src/damage_estimator/uk_letter.py`, Hydrogen, $2.12): S found 11 of 26, N right 20 of 21, together 31 of 47** (16 questions: 10, 15, 25; always S: 26). Chance alone would do this well about 3 times in 1,000; for the 16 questions it was about 1 in 3. One run, the wording was written before it and not changed. Results: `results-uk_letter-gemini-4-hydrogen/`.
- **When it says S it is right 11 of 12 times. When it says N it is right only 20 of 35 times: an N is no all-clear.**
- New S cars found: Fiat Tipo, Nissan Juke 72893206, Citroen C4, Toyota Yaris. Lost against the 16 questions: Nissan Leaf, Nissan Juke 79386586, VW Golf. Five N cars put right, only the Peugeot 208 with the dented roof stays wrong.
- On all 15 missed S cars it wrote that no structure is damaged: it takes "the photos do not show it" for "it is not there". By Claude's eye (3 photos per car) two of them do show something: Suzuki Vitara 59441476 (scraped windshield post) and Mini 79482866 (bent edge over the rear wheel). On most of the others no bent skeleton metal can be pointed to. On at least three a front wheel is pushed out of place (Mercedes 77337526 and 77790986, Mokka 80267416); not compared with the N cars.
- S is not the same as "needs the Frame Straightening Machine": the Suzuki and the Mini are lightly hit. And several N cars are only stripped of parts, so they are easy.
- No answer rested on an S or N written in a photo. On the Audi A5 (79580676, N) it also used the yard's chalk notes.
- Both ways together (either one says S): 14 of 26 S, but 6 N cars wrong. No gain.
- **Best 2 of 3 runs (owner's idea, same day, $2.34 more): S found 12 of 26, N right 19 of 21, together 31 of 47, the same as one run.** The third run was made only for the 5 cars where the first two differed (`--run 2`, `--run 3`, folders `...-run2`, `...-run3`). Won: Ford Capri 66163296. Lost: blue Peugeot 208 77514856 (N, called S twice). Suzuki Vitara got S once in three. On 13 of the 14 missed S cars both runs said N: these misses are not chance, so asking again does not help.
- **Fired airbags as a second sign (found 2026-12-24 in the saved answers, free, after seeing the results, so not proven):** fired on 10 of 26 S cars and 2 of 21 N cars. "S, or an airbag fired" on the first run: S 16 of 26, N 18 of 21, together 34 of 47. On the old 21 US cars, from the reports: fired on 8 of 10 bent and 5 of 11 straight cars, so the sign is weaker there. Next idea, waiting for the owner's yes: the direct question plus "did an airbag fire?" on the 22 cars of the first fair test. Of those, 10 of the 12 straight ones are UK cars, not US cars.
- **Five other wordings (owner's idea, 2026-12-24, $5.63): the plain "Does this car have structural damage, and why?" is the best so far: S found 17 of 26, N right 18 of 21, together 35 of 47** (S or N: 11, 20, 31). When it says yes it is right 17 of 20 times, when it says no 18 of 27 times. Wordings: `data/frame_signs/direct_questions.json`, asked with `--version <name>`; results in `results-uk_letter-gemini-4-hydrogen-<name>/`.
  - First on the 24 hard cars of `uk_cars_2026-12-24/hard_24.json` (14 missed S, 10 crashed N): structural 6 S and 7 N right, workshop 3 and 7, hidden 8 and 5, fixed_price 7 and 5, proof 14 and 0 (it calls every car S: useless). Asking Gemini to think of hidden damage or of its own money finds more S cars but calls as many N cars S. Only structural was then run on the other 23 cars.
  - **Not proven:** it is the best of six wordings on the same cars, one run. Check it unchanged on cars it has not seen before using it.
  - N cars called S: Peugeot 208 77514856 and 80907396, Toyota Hilux 78134946. S cars missed: 59441476, 73481586, 77337526, 77574866, 79339016, 79482866, 79901146, 80267416, 81691746.
  - The fired airbags add nothing to it (again 35 of 47).
  - By Claude's eye the photos show the named damage on the VW Golf, Vauxhall Corsa, Mercedes CLA 71406586 and Kia Sportage 79875026 (lower front beam bent; Claude had called it straight before). On the Nissan Juke 79386586 and the Mercedes EQC it can't be seen, so a right answer does not always have a right reason.
- **Combinations of the questions, like a small machine learning (owner's idea, 2026-12-24, free):** 1,467 ways to count the saved votes (S or N twice, structural, the 16 questions, single signs, airbags) tried on the 47 cars. The best gets 37 of 47. But a rule picked on two thirds of the cars gets only 69 of 100 on the other third, structural alone 74 of 100; with the answers shuffled the best rule still gets 29 of 47 on average and up to 36. So 47 cars are too few to learn a rule. On the 24 hard cars, with the five wordings too, no combination beats 14 of 24, which is what calling every car S gives.
  - **One simple rule, fixed before the final test: bad if "S or N" says S or "structural" says yes.** Here S 18 of 26, N 18 of 21, together 36 of 47. The owner said yes; result below.
- **FINAL TEST, 46 locked UK cars, the fixed rule, once (2026-12-24, Hydrogen, $3.63): S 12 of 25, N 20 of 21, together 32 of 46.** Always answering S would give 25. "S or N" alone: the same 12 and 20. "structural" alone: 11 and 20, together 31. The 36 of 47 on the practice cars was too good for the S cars (18 of 26 there, 12 of 25 here).
  - When the rule says "bad" it was right 12 of 13 times here (30 of 34 on all 93 UK cars). When it says "fine" it was right only 20 of 33 times (38 of 59 on all 93). **So a "bad" is useful as a warning, a "fine" must not be shown as an all-clear.**
  - Missed S: 64705856, 66909776, 73402736, 73946946, 74023106, 75946516, 76503296, 76790336, 77323376, 78120466, 78122106, 79114966, 79132816. N called S: 78152536.
  - Handwritten letters N and S on 9 cars' windshields were covered in the copies (`locked_cars/`; 15 photos): 71524836, 78105716, 82131856, 64705856, 77858356, 77512306, 75957316, 76309466, 76307876. No "CAT" writing found. No answer refers to the yard writing. Other yard codes (R, 1, D, H, lot numbers) were left. Photo 2 of 76790336 shows another lot number (74567326) on its sticker.
  - **Owner's rule (2026-12-24): improve only on the 47 practice cars, never on the 46 test cars.** Do not build a question from what the 13 missed test cars show. They were looked at, so the next final test still needs new cars.
  - **The owner's sign: uneven gap between the front fender and the front door** (seen by the owner on a test car, CR-V 76503296 photo 14, wide in the middle and closed at the bottom; Claude had missed it). Checked on the 47 practice cars only: none of our 16 questions asks for it. Question 11 asks only whether the gap is gone. On CLA 73481586 Gemini wrote "there is a wide open gap" and still had to answer no. Of the 8 missed S practice cars, 2 show it by Claude's eye: CLA 73481586 (photos 1, 9) and CLA 77337526 (photos 10, 13). In Gemini's saved words the gap on the hit side is closed or sounds different from the other side on 8 S cars (closed: 69074386, 76161186, 79921736; different: 73481586, 77337526, 77790986, 78336376, 79901146) and on 1 N car (closed: 79886566). That is only a reading of old words, not a test. 6 of the 8 S cars are already found by the fixed rule, so the sign can add about 2 cars (the two CLAs): at best 38 of 47 instead of 36. Run the same day, see the next point.
  - **Run on 24 Dec with the owner's yes: the gap as its own question** (`door_gap.py`, tests in `tests/test_door_gap.py`, 47 practice cars, Hydrogen, once, $1.71). Gemini hears nothing about S or N; the rule was written before the run: bad if the fixed S/N rule says bad or the gap is uneven on one side. **37 of 47 instead of 36: S 20 of 26, N 17 of 21.** The gap alone: uneven on 13 cars, 12 of them S. Four groups: S/N bad and gap uneven 10 S, 0 N (the surest group); S/N bad, gap not uneven 8 S, 3 N; S/N fine, gap uneven 2 S (both CLAs), 1 N; S/N fine, gap not uneven 6 S, 17 N. The N car is the Audi Q3 79886566: its panel is really pushed onto the door (Claude's eye), so Gemini saw right and the label still says N. By Claude's eye the gap looks even on 2 of the S cars called uneven (66163296, 79386586). One run only, on cars we already knew: no proof. Never run on the 46 test cars: the sign comes from one of them, so that would be no fair test. Answers: `data/frame_signs/results-door_gap-gemini-4-hydrogen/`.
  - **Second sign, from the owner's question about the Suzuki Vitara (59441476, photo 9, practice car, S, missed):** the windshield post and the roof edge are hit and deeply scraped. Gemini saw it ("scraped A-pillar and cant rail remain straight") and still said N, because it only counts bent metal. In Gemini's saved words on the 47 cars, hit marks on a post or roof edge stand on 2 cars only: this Vitara (S) and the Peugeot 208 80907396 (N, already called bad). So a rule "hit marks on a windshield post or roof edge = bad" would give 37 of 47 instead of 36, but one S and one N car prove nothing. Not built, not run.
  - **Hints in the photos (the owner's question, 24 Dec, free, the 47 practice cars, all 702 photos):** the model gets only "Photo 1:", "Photo 2:" and so on plus the question: no lot number, file name or letter. A text reader and Claude's eye looked at every photo. On 5 cars an S or N is written on the windshield by hand: 73481586 (truth S: circled S 1 R, and "S/"), 75887806 (truth S: circled R N 1), 77337526 (truth S: circled R N 1), 69847216 (truth N: circled N, photo 1 was forgotten in the first covering), 59765226 (truth N: large yellow N). **An N stands on two S cars, so the circled letter is probably a yard code and not the UK letter** (guess: runs, drives, number of keys; not checked). Gemini went against the letter on 2 of the 5 (73481586, 75887806). On 77337526 the N may have misled it, on the two N cars it may have helped. In 336 saved answers (S or N, structural, 16 questions, gap) no answer names an S or N written on a car. That is no proof that it had no effect.
    - **Confirmed with Copart's own details (24 Dec, from the owner's two JSON files): the letters are a yard code, not the UK letter.** N = "Does not run" (2 of 2 cars with details: 75887806, 69847216; 59765226 says "Unconfirmed"), D = "Runs and drives" (7 of 7), H = hybrid (2 of 2). S = "engine starts" is still a guess: the details of 73481586 are empty. Asking the 5 cars again is not needed for this.
    - **Covered with a grey box, 16 photos on 8 cars:** the 5 cars above, one unclear letter on the Mini 79482866, and the circled H on 72576326 and 79482136, which looks like an N in small photos. List: `uk_cars_2026-12-24/photos_before_covering/covered.json`; the uncovered photos are in the same folder. All answers so far were made BEFORE this covering (only 53415905 and photos 2 and 13 of 69847216 were covered earlier). Not asked again yet: ask the owner first.
    - Left as they are: R, D, 1, lot numbers, "Copart" (Audi Q3), and the yard's repair notes (79580676 "Do not start", "Renew", "Bent" on the radiator; 80549596 "Repair", "Previous filler work"; 79482136 "Crack"; 79339016 circled dents). They speak about damage, not about S or N; Gemini read some of them.
    - The 46 locked cars were not looked at again. Their letters were covered before the test (see above), but the first covering of the practice cars had missed some, so a few may be left there too.
  - **The 6 S cars still missed with the gap question, looked at up close (Claude's eye, corrected 24 Dec):** Nissan X-Trail 81691746: the black metal bar with the hood lock is pushed back in the middle (photo 7), Gemini wrote "straight", so it is wrong there. Mini 79482866: the metal edge above the right rear wheel is torn and crumpled (photo 15). Suzuki Vitara 59441476: post and roof edge scraped (photo 9). Jeep Renegade 77574866, Nissan Leaf 79339016, Vauxhall Mokka 80267416: no clear bent skeleton in the photos. Earlier comments that called the X-Trail and the Mini harmless were wrong.
  - Pictures of all 47 with the result in the title: `data/frame_signs/uk_cars_2026-12-24/practice_47_pictures/` (8 S missed, 3 N called bad, 18 and 18 right).
  - **The 13 missed S cars looked at by Claude's own eye (2026-12-24, free, not checked by anyone who knows cars):**
    - The photos show it, 1: 76503296 Honda CR-V (white inner metal at the left front looks crushed, photo 9; the right side, photo 13, looks fine; a white bag hides part of it. The welded right rear side panel is dented too, photo 10).
    - Only a weak sign, 4: 64705856 Corsa (lower door crushed, edge below it wavy, photos 1 and 9), 74023106 F-Pace (seam between two metal parts at the right rear looks open and brown, photo 3; left side is a clean line, photo 9), 77323376 Cupra Leon (red metal at the right front sticks out, photos 2 and 7), 79114966 Grand Scenic (front door crushed into the fender, door strap torn, photos 10 and 14).
    - The photos do not show it, 8: 66909776 Tesla Model 3 (trunk never opened), 73402736 Ariya (dented side only from far away), 73946946 BMW i4, 75946516 Picanto (front open, metal looks straight), 76790336 Tucson (too dark), 78120466 Fiat 500 (only dents), 78122106 Sportage (front open, metal looks straight), 79132816 C-Class (hood never opened).
    - If this is right, these photos let anyone find at most about 17 of the 25 S cars. An own model on the same photos would meet the same wall.
    - Fired airbags on the 46: 11 of 25 S, 3 of 21 N. "Rule or airbag" would give S 16 of 25, N 18 of 21, together 34 instead of 32; on the practice cars 36, no change. Counted after seeing the results, so no proof.

**Copart UK (2026-12-24):** the owner offers 100s of bent and not bent cars and wants to focus there. Plan: 50 S and 50 N first, all photos per car, badly crashed N cars, popular models, half locked for a final test. Copart's written permission first, a text for it was given to the owner. No automatic collecting without it.

**The owner's two JSON files (24 Dec 2026, repo root):** `structural_damages.json` (271 S links) and `nonstructural_damages.json` (276 N links): lot link, photo links, category, primary damage, run condition, key, mileage, value. Saved by the owner's own browser add-on (`copart-grabber/`). Checked by Claude, no photo opened or downloaded:
- No lot twice, none in both files. Every car with details has the right letter (64 S, 250 N).
- **Complete (photo links and details): only 43 of 271 S, but 234 of 276 N.** 207 S and 26 N cars are fully empty, 21 S and 16 N have details but no photo links. Likely reason: the add-on saves once, 3 seconds after the page opens. Some saved cars have only part of their photos (Audi A5 79580676: 3 of 12).
- New and complete: 35 S and 200 N. With the 93 cars we already have: 86 S and 242 N. If all empty cars were filled: about 273 S and 283 N.
- **Trap:** the complete S cars are hit at the front in 23 of 43 cases, the N cars in 205 of 234. A model could learn "rear or side hit = S". Match the place of the hit, or compare front hits only. Same model on both sides: up to 153 pairs over all links.
- To leave out of N (7 of the complete ones): stripped 2, vandalism 2, flood 1, fire 1, altered VIN 1 (this one is 59765226, in our 47).
- All photo links end in `_hrs`. 23 of the 44 complete cars that we know from the older list had only the smaller `_ful` photos, so some links may not open. Not tested.
- The older list (`copart_parse/`) gave lot 79848636 the photos of 79482136; the new file has it right. 79848636 is not in our 93 cars.
- **Collected good cars (state 24 Dec, after the check of all photos):** `good_cars_json/structural_good.json` (216 S) and `nonstructural_good.json` (281 N), same form as the owner's files, photo links and details. These files still hold some locked test cars; `skeleton_model check` counts what may be learned from: 231 S and 252 N, practice cars included. N links without photos: `good_cars_json/still_missing_N_(22_cars).txt`. The lists in `s_cars_without_photos/` are an older state. **Still needed: N cars hit at the rear (14 against 42 S) or side (16 against 22 S).** 8 N cars with other damage (stripped, vandalism, flood, fire, altered VIN) should be left out of training. All 23 N cars labelled Rear End were looked at by Claude's eye on 24 Dec: the Ford Fiesta 79483696 has no body damage and is out (`left_out.json`); the Seat Ateca 72891306, Mercedes E-Class 80260106 and Peugeot 2008 80924406 have only scratches or tiny dents and are out too. **Rule (owner, 24 Dec): in every car the damage must be clear in the photos; cars with little damage go out.** The Mercedes C-Class 79117376 and the Corsa 81108466 are labelled Rear End but are hit at the front, so they are not counted as rear. **Side N cars, 25 looked at by Claude's eye on 24 Dec (the 3 locked test cars 76309466, 77512306, 81111616 were not judged):** 11 new cars with clear damage added; 3 new ones with little damage left out (67229916 Tiguan, 78560476 Mercedes E220d, 80290466 Tucson). 4 older cars with little damage taken out with the owner's yes: 65609096 Tiguan, 74405856 L200, 77133346 BMW 520, 80276726 CX-5. **All other 488 learning cars, S and N mixed and the letter hidden, were looked at by Claude's eye on 24 Dec (the owner asked for it and for taking the undamaged ones out): 23 out, 14 S and 9 N, each with its reason in `left_out.json`.** Only clear cases were decided this way, nobody else checked them. Careful: 14 real S cars show no clear damage in the photos. The model never learns from such cars, so its score on the learning cars will look better than real life; the locked cars were not cleaned. Handwriting on the paint (Focus 81689676 "NEW" and "Dent on", Discovery Sport 77338556 letters and arrows, Rifter 74805366 "new", Captur 77331616 "New", Kuga 69401696 circles and the letter S for scratch, although it is an N car) must be covered before training.
- **Trap in the owner's new add-on (`copart-grabber/content.js`, version of 08:57):** it also saves the photos of the 12 "similar cars" on each page. Telling them apart: own photos have `/ids-c-prod-lpp/` in the address, the similar cars only `/lpp/`. Tested on 137 cars: after the cleaning no photo is in two cars, 12 to 26 photos per car. Every new download needs this cleaning; the files in `good_cars_json/` are clean.
- Still missing: Copart's written yes for training.

NHTSA sends trained people to crashed and towed cars. They photograph and measure them, about 3,000 crashes a year. From the [2017 manual](https://lindseyresearch.com/wp-content/uploads/2019/11/Crash-Investigation-Sampling-System-2017-Analytical-User%E2%80%99s-Manual.pdf):
- **`ENDSHIFT`, yes or no: "the impact resulted in the shifting of the end structure"** (manual page 92, per hit). This is what happened to the Forester (front pushed sideways) and the Jeep (frame end bent sideways). A person who saw the real car wrote it down.
- `WBLEFT` and `WBRIGHT`: distance between front and rear wheel after the crash, left and right, in cm (pages 142 to 144). A difference can also come from broken wheel parts.
- `DAMAPILLAR`, `DAMBPILLAR`, `DAMCPILLAR`: damage to the roof posts (same table, page 78). Together with `ENDSHIFT` this comes close to "skeleton damaged".
- Also depth of the damage and how far the cabin was pushed in.

US cars, and photos much like the auction photos (see the paper below). **Not every bent frame is an end shift, and an end shift does not say "machine".**

**Still not known:** whether the case photos may be used in a commercial product (ask NHTSACrashDataSupport@dot.gov), and whether they give out photos in bulk. The paper below calls the data openly available.

**Suggested next step:** the owner downloads about 10 shifted and 10 lightly hit cars by hand with "Download Case Files" (case numbers from the list), and Gemini gets the same 16 questions. Ask before the paid run.

## The closest paper, read in full (2026-12-23)

"From Wrecks to Wisdom", Valach, Diviš, Gruber, University of West Bohemia, arXiv 2609.39486, 30 September 2026, not yet peer reviewed as far as the text says. The owner has the PDF on the Desktop. **It does not ask whether the frame is bent**, and it does not mention `ENDSHIFT`.

Data: US government cases (CISS, "openly available"), 15,200 to learn, 1,150 to tune, 1,150 to test. Up to 9 photos a car.

| Question | Always the most common answer | Their model |
|---|---|---|
| Which side was hit | 65 of 100 | **92** |
| Where along the car | 38 | **60** |
| How deep, exact step of 9 | 44 | 54 (86 when one step off counts as right) |
| Kind of damage | 75 | 79 to 80 |
| How high the hit was | 90 | 90, nothing learned |

- **Rare kinds are almost never recognised** (macro-F1 0.29 for the kind of damage, 0.20 for the height). A bent frame may be rare too: collect enough yes cars.
- Their failures: the damaged side is missing or covered, **small visible damage after a hard hit (our Jeep)**, rare kinds, too many close-ups.
- For speed change they give no comparison with a simple guess, so nobody can say if 7.45 km/h error is good. No code or model released, as far as the paper says.

**What to copy:**
1. Give each photo a fixed place by viewpoint (front, rear, left, right, four corners, top). Error on the hit direction 20 degrees instead of 25. Sorting by a program works as well as by hand.
2. Throw out wheel close-ups and photos where the car is small.
3. Leave out random photos while learning, so that missing views do no harm.
4. Split by case, never by photo.
5. Compare with "always the most common answer". They do, and it shows which results are worth nothing.
6. Learn an easy question first (hit direction), then the hard one. Their joint model did better this way, but they say themselves that the reason is not proven.

**What is different from our plan:** they retrained the whole model (SwinV2-base, photos at 640 x 640) with 15,200 cases on one rented-class GPU (A40 or L40S). The training time is not given. We planned to train only the last step with 300 cars on the Mac. That stays the cheap first test, but 300 cars is 50 times less.

**The photos look like ours.** Figure 2 (page 6): whole cars from all corners, many in salvage yards, among them what looks like a Hyundai Elantra and a Kia. Claude had told the owner that these photos are very different from auction photos. That was wrong. **Trap:** measuring tapes and poles stand next to some cars; the model may learn the tape instead of the damage.

**Changed advice: US government photos first, Copart UK second.** The photo argument for Copart UK is gone, the marks come from trained people, and the cars are US cars. Open: how many cars have `ENDSHIFT` = yes, and may the photos be used in a product.

**Idea, not agreed with the owner:** learn "reading a crash" from the government cases first, then the bent question. Worth a mail to the authors: may we use their model, and did they look at `ENDSHIFT`?

## Copart UK: links for the owner to look at

Found in search results; Claude did not open them. Copart shows a bot check to programs: do not try to get past it, and do not collect anything automatically.

- Salvage Toyotas, with a filter "S Repairable Structural": https://www.copart.co.uk/vehicle-search-make/salvage/toyota (a saved copy showed 814 cars, 295 of them S)
- Mercedes: https://www.copart.co.uk/vehicle-search-make/mercedes (saved copy: 990 cars, 301 of them S)
- What S means: https://www.copart.co.uk/content/uk/en/landing-page/buy-category-s-cars (Copart says over 100,000 S cars a year)
- Second place, IAA UK: https://iaai.co.uk/ (says that listings can be viewed without an account)

What the owner should look for, on about 10 S and 10 N cars: is the mark on the page, how many photos are there, is there a photo from below, and do light hits exist in S and heavy hits in N?

## More data: where from? (looked up 2026-12-24)

- **Copart UK stays first.** Its own pages say over 11,000 new vehicles a week (all kinds) and over 100,000 S cars a year; the permission covers 15,000 cars. The limit is the clicking by hand, not the number of cars. Do not suggest asking Copart for lists or favours (owner).
- **No UK archive of sold cars found** like bid.cars. autoauctions.io did not load (not checked).
- **IAA UK** (auctions.iaai.co.uk): S and N with a filter, about 3,200 cars on 24 Dec (all letters), one car checked had 25 photos. Its terms (3.2) forbid copying the photos without written permission.
- **Australia, best marks found so far.** The write-off register names the place and the kind of damage: A, B = panel, **C = heavy structural (replace), D = light structural (repair)**, with places such as 16 firewall, 17 and 21 structural rails, 22 to 29 pillars ([South Australian guide](https://www.sa.gov.au/__data/assets/pdf_file/0013/11236/MR78-Guidelines-for-the-South-Australian-Written-Off-Register.pdf), pages 17 to 20). Not checked: whether auctions (Pickles, Manheim, IAA Australia) show these codes next to the photos, and their photo rules; Pickles, Manheim and Copart Australia refuse programs, so only by hand.
- **Copart UK is used up for now (owner, 24 Dec):** about 1,500 cars with S or N online; the ones we do not have show no damage. Only newly listed cars are left there.
- **New Zealand, Turners** ([damaged cars](https://www.turners.co.nz/Damaged-Vehicles/Damaged-Cars-for-Sale/)): car pages carry photos and a "Damages" line, often with the words "structural damage" (seen only as search snippets, for example a [2005 Toyota Yaris](https://www.turners.co.nz/Damaged-Vehicles/Damaged-Cars-for-Sale/toyota/yaris/28148364/)). Good yes marks; missing words do not mean that the skeleton is fine. Many are old cars. The site did not load for Claude: number of cars, photos per car, whether sold cars stay online, and the photo rules are not checked.
- **Canada, Manitoba** (sold through IAA): ["Salvageable with Exception"](https://www.mpi.mb.ca/salvage-terms-and-conditions/) = cosmetic damage only, so a good no mark; "Salvageable" = collision or structural damage or both, so no use as a yes mark. Not checked: whether the car page shows it.
- **France:** an expert checks four points, one of them the bent chassis, floor or carrying parts (VGE procedure). No auction found that shows it next to photos. **Ireland:** sources disagree on S/N or the older C/D.
- **Australia, second look (24 Dec):** no S or N there; cars are "repairable" or "statutory" write-offs. Two searches found no archive of sold cars like bid.cars. The damage codes of one car can be looked up by its VIN in the official [PPSR register](https://www.ppsr.gov.au/understanding-written-vehicle-codes) (incident, place, how severe; small fee per car, not checked). So auction photos plus the VIN plus the register would give very good marks, one car at a time. Not checked: photo rules of the auctions, whether they show the VIN, whether the register may be used for this.
- **Canada, Ontario: marks as good as S and N by law (read 24 Dec, [O. Reg. 376/02](https://www.ontario.ca/laws/regulation/020376)).** "Salvage" there = total loss AND at least one skeleton part must be replaced (torn, kinked or bent beyond repair standards); a certified mechanic or body repairer must inspect the car. A total loss without that is not branded, so "no brand" on a crashed, written-off Ontario car is close to N. Traps: the list also holds the **radiator support** and the engine sub-frame, so an Ontario "salvage" is wider than "bent body"; skeleton parts that can be repaired do not count; the rule is Ontario's, other provinces differ (not checked); no brand can also mean "not a write-off" or "not reported yet". IAA calls them "non-branded repairable" cars.
  - Not checked: ca.iaai.com and copart.ca stay empty for Claude, so whether the car page shows brand and province, the number of cars and the photo rules are open.
  - bidhistory.info keeps sold Canadian cars with photos, but only 38 of IAA Canada, the one page opened showed no brand, and its terms forbid copying.
- **US government crash cases** (see above): about 17,500 cases in the paper; `ENDSHIFT` marks are rare, photos only by hand, use in a product not cleared.
- **USA, other sources (24 Dec):** Copart US has the code "FD, frame damage reported", but its own help page says that the codes may be inaccurate and must not be relied on, and we have no photo permission there. Dealer auctions (Manheim and others) announce structural damage by a [common policy](https://www.naaa.com/Policy/9_2007StructuralDamage.pdf), but they are for dealers and sell mostly normal used cars. The government cases stay the best US source.
- **Free picture collections** (CarDD, Roboflow): dents and scratches, no "skeleton damaged" mark found; CarDD is not for commercial use.

## Permission

**Copart UK said yes (seen by Claude as screenshots, 24 Dec 2026).** "Photo Use Authorisation Agreement", signed for Copart UK Limited by Osman Beale, Chartered Legal Executive, on 24 Dec 2026; the owner's own signature was still open that day. In short:
- Allowed: use vehicle photos from copart.co.uk to train an **experimental** version of the model, and download them from the site. At most 15,000 cars. Free in the experimental phase.
- **Not allowed without a separate written yes: selling the model or putting it into a paid product.** Copart may look at the experimental version first.
- Either side can end it in writing. **Delete all photos within 30 days** after it ends, or after Copart says no to commercial use.
- It covers copart.co.uk only, not the US site and not IAAI. It says nothing about giving the photos to others.

What follows is from before that yes.

- Viewing is fine. **Saving photos for training needs a written yes first.** Copart UK's copyright page allows personal use only. Its image license (dated 2010) forbids automatic collecting and allows photos only for selling the cars.
- Where to write: Copart UK Limited, Legal Department, Acrey Fields, Woburn Road, Wootton, Bedfordshire, MK43 9EJ. General address: member.services@copart.co.uk. Another Copart page names the US legal department in Fairfield, California instead.
- The owner sends it, not you. Draft:

> Hello,
> we are a small company that imports cars. We would like to use photos of past Copart UK lots, together with their category (S or N), to train a computer model that recognises structural damage. We need about 300 cars to start.
> 1. May we use the photos and the category for this purpose, in a commercial product? What would it cost?
> 2. Can you send us the data, or how may we collect it?
> 3. Is the category decided by a person who inspected the car itself, or from photos?
> The photos would not be published or passed on.
> Thank you.

## The model code (24 Dec 2026, asked by the owner)

`src/damage_estimator/skeleton_model.py`, tests in `tests/test_skeleton_model.py`. It follows step 4 below: DINOv2 fixed, a small last step on top, all photos of one car together, counts only on cars it had not seen, next to a simple rule that knows only the place of the hit. Tested with made-up pictures and numbers only. The real DINOv2 ran the whole way on 24 Dec with drawn pictures (50 made-up cars, all right; that only shows that the code works, not that it finds bent cars). About 0.1 seconds a photo on the Mac. Not used as input yet: what the auction page says.

Still missing:
1. **Copart's written yes: there since 24 Dec 2026**, for a test version only, see Permission.
2. **The photos as files: done 24 Dec**, all 483 learning cars, about 1 GB in `engine/data/skeleton_model/cars/` (`download` step).
3. **Covered handwriting:** 16 cars in `good_cars_json/writing_on_paint.json` stay out until it is covered.

PyTorch and transformers were downloaded on 24 Dec with the owner's yes (`uv run --with torch --with transformers`), and DINOv2 is on the Mac.

**First training on real cars (24 Dec 2026, DINOv2, 231 S and 252 N, $0): weak.** Counts on cars it had not seen, average of 5 ways to cut the groups:

| Cars | S found | False alarms |
|---|---|---|
| All | 157 of 231 | 93 of 252 |
| Only cars with 12 to 15 photos (the honest one) | 106 of 170 | 57 of 157 |
| The same, front hits only | 65 of 100 | 69 of 130 |

- **Trap found: the number of photos gives the letter away.** 61 N cars have fewer than 12 photos, only 10 S cars. A rule that sees only that number finds 184 of 231 S with 143 false alarms. So count on cars with 12 to 15 photos, where that rule is no better than guessing.
- The place of the hit alone, on the same 327 cars: 69 of 170 S, 27 false alarms. Taken together about as good as the photos. On front hits the photos are hardly better than guessing.
- With shuffled letters the code finds nothing (119 of 231 S, 131 false alarms), so it does not cheat.
- By the stop rule below (many false alarms) this version is not usable for buying.

**More tries the same day, all on the same 327 fair cars (170 S, 157 N, 12 to 15 photos each), average of 6 ways to cut the groups, $0.** Scripts: `engine/data/skeleton_model/tries_2026-12-24/` (run with `uv run python <script> dinov2` or `tipsv2`).

| What the model sees | DINOv2: S found, false alarms | TIPSv2: S found, false alarms |
|---|---|---|
| All photos | 107, 57 | 102, 49 |
| All photos + place of the hit as a word (the owner's idea) | 101, 57 | 112, 55 |
| Only the photos of the hit part (the owner's idea) | 108, 55 | 106, 50 |
| **Hit part + close-ups** | 108, 55 | **115, 55** |
| Check: photos without the hit part | 80, 55 | 101, 63 |
| Own model for front hits (100 S, 130 N): front + engine + close-ups | 60, 51 | 61, 45 |

- TIPSv2 (Google, 2026, Apache 2.0) is a little better than DINOv2 everywhere, but the gap is as small as the luck between two runs. Both together are no better. TIPSv2 lies in `~/Desktop/tipsv2-b14` (the owner wants to delete it easily); `--model tipsv2` uses it.
- Every photo has a name for what it shows (front, rear, close, engine, boot, under, rest) in `engine/data/skeleton_model/views.json`, in the order of the photos. Made from groups of similar photos, named by Claude's eye; about 1 or 2 wrong in the samples looked at.
- **The clearest cases are the useful part** (TIPSv2, hit part + close-ups). Sorted from most S to most N: of the 30 clearest S, 27 are S; of the 50 calmest, 40 are N. Many of the clearest are rear hits, where most of our cars are S anyway. **Front hits alone** (100 S, 130 N): of the 30 clearest about 22 are S (13 by guessing), of the 30 calmest about 25 are N (17 by guessing). Shuffled letters: nothing found.
- **More cars help:** how often an S car is ranked above an N car, of 100: 63 when it learned from 65 cars, 69 from 130, 72 from 196, 74 from 261 (guessing is 50). Still rising.
- **The same as "% right" (24 Dec, `tries_2026-12-24/more.py`, 324 fair cars, TIPSv2, hit part + close-ups, average of 12 runs, always saying S = 52):** learned from 32 cars 54, 65: 57, 97: 60, 130: 62, 162: 64.5, 194: 65, 227: 65.6, 259: 65.5. **It has been nearly flat since about 160 cars.** Runs differ by 3 to 4 points, so a small rise can hide. Claude's guess for 500 more cars went down from 72 to 67 to 70.
- **More photos of each car help too:** 1 photo 59, 2: 63, 3: 64, 4: 64, all of the hit part and close-ups (5 on average) 66.
- **Our model and Gemini together (the owner's idea, 24 Dec, free, `tries_2026-12-24/with_gemini.py`):** 44 of the 47 practice cars (24 S, 20 N), Gemini's saved answers (S if "S or N" says S or "structural" says yes), our model learned from the 293 other fair cars. Right: Gemini 34 of 44, ours 32, always S 24. **Both agree on 32 cars, 27 of them right: both S 16 of 18, both N 11 of 14.** They disagree on 12 cars (5 S, 7 N): there "not sure" is the honest answer. Our model's 14 surest S were all S. Forcing an answer on every car brings nearly nothing (35 of 44). Careful: Gemini's questions were chosen on these same cars (on the locked cars it found only 12 of 25 S), so expect less on new cars.
- **Deeper training (24 Dec, free, `tries_2026-12-24/deep.py`, about 80 minutes on the Mac): no real gain.** The last 2 of 12 layers of TIPSv2 were allowed to change, 324 fair cars, photos at 336 pixels, settings fixed before, two full rounds. Right on new cars: old way 64.2 and 63.9%, first way (starting from today's last step) 64.5 and 63.9%, second way (last step from zero) 65.4 and 64.5%. In round 1 the second way fixed 28 cars and broke 24, in round 2 it fixed 32 and broke 30. Order S before N 69 to 70 or 71. Learned cars 85 to 100%: it learns, but mostly the cars themselves. Check with shuffled letters: 44%, so nothing leaks. Not worth repeating before there are far more cars.
  - With Gemini on the 31 practice cars in this set (`deep_with_gemini.py`), second way: agree on 21 and 23, right 19 and 19; both say N: 11 of 11 in one round, only 10 of 13 in the other. The old way: 18 of 21 and 15 of 18. **So "both say N" is no all-clear.**
- **Gemini on all fair teaching cars (24 Dec, the owner's yes, $10.58; `tries_2026-12-24/ask_gemini.py`, compared with `together.py`).** 324 cars, 168 S, 156 N, question "structural", 12 rounds; our model and the rule are always judged on cars they did not learn from:

| | Right | Says S: right | Says N: right |
|---|---|---|---|
| Our model alone | 65.5% | 112 of 168 | 100 of 156 |
| Gemini alone | 67.3% | 78 of 94 | 140 of 230 |
| Small rule that learned whom to trust | 70.0% | 109 of 148 | 118 of 176 |
| The rule's clearest half (162 cars) | 81.2% | 71 of 83 | 60 of 79 |
| Only where both agree (207 cars) | 75.7% | **64 of 72** | 93 of 134 |
| Both say S and ours very sure (more than 1 spread above the border, fixed before the run) | | **35 of 36** | |

  - Only the 293 cars that were new for Gemini: the same picture (both S 56 of 63; very sure 30 of 31). Front hits only: both S 34 of 41, very sure 13 of 14. Rear, side and unclear hits are mostly S in our set (68 of 95), which makes "S" easier there.
  - **"Both say S" is a useful warning; "both say N" is wrong for 3 of 10 cars: never an all-clear.** The warning finds 64 of 168 S cars, the very sure one 35.
  - Half of our cars are S. Where fewer cars are bent, a larger part of the warnings will be false.
- **Red = Gemini and our model both say S. More cars for our model hardly move it (24 Dec, `red_by_cars.py`, 16 rounds):** learned from 32 cars red catches 27 of 100 S, 65: 29, 130: 33, 194: 37, 259: 39; right 86 to 89 of 100 throughout. Gemini says S on only 78 of 168 S cars (46 of 100), so red cannot go above that: Gemini is the limit now.
- **Bigger eyes, TIPSv2-L (24 Dec, free, `bigger.py`, in `~/Desktop/tipsv2-l14`, 2 GB, checked): no gain.** Same 324 cars, photos and cuts, 16 rounds: alone 65.9 instead of 65.7%, both eyes together 66.2; red 62 of 71 right instead of 65 of 73, both together 64 of 74; the rule 70.3 to 70.5 instead of 70.2. The owner may delete the folder. The small one (`~/Desktop/tipsv2-b14`) is still needed.
- **Three steps instead of yes or no (24 Dec, the owner's yes, $4.32, `three_steps.py`): the rule fixed before the run was not met.** 100 teaching cars by chance, 50 S and 50 N, the same question, answers shown / signs / none. shown 20 cars (14 S), signs 20 (16 S), none 60 (20 S). Gemini alone 70 right instead of 60 with yes/no on the same cars (15 fixed, 5 broken). Red with "shown or signs" and ours S: 21 of 28 right, catches 21 of 50 S; today's red on the same cars 14 of 17, catches 14. More caught, but 76 of 100 right, not the 85 asked for. "Signs" is mostly airbags fired plus a hard hit. "None" and ours N: still S in 12 of 39 (before 18 of 46). Usable at most as a weaker, orange warning. These 100 cars are harder than the average: today's red is right on 80 of 100 here, 88 on all 324.
- **The 46 locked cars can prove little about red:** Gemini said "structural" on only 12 of them (11 right), and red can only be a part of those. Fresh cars are better.
- **The whole system on 33 US cars (24 Dec, the owner's yes, $1.02, `us33.py`, rules fixed before; 20 bent, 13 straight).** Our model learned from the 324 UK cars only, Gemini got the same "structural" question.

| | Right of 33 | Bent found of 20 | False alarms of 13 |
|---|---|---|---|
| Our model alone | 16 | 9 | 6 |
| Gemini alone | 23 | 13 | 3 |
| Small rule from the UK cars | 21 | 14 | 6 |
| Both say S ("don't buy") | | 8 | 3 |

  - "Don't buy" was right on 8 of 11 (UK: 64 of 72); both say N: 6 of 13 still bent; they disagree on 9, 6 bent. Ours very sure and Gemini S: 3 of 4.
  - **Our own model does not carry over to US cars:** it puts a bent car above a straight one in 58 of 100 pairs (50 is chance, UK 73). It adds nothing to Gemini here: Gemini's yes was right on 13 of 16, with ours added on 8 of 11.
  - The 3 wrong "don't buy": Tiguan (118) and Model 3 (355), both noted as close calls before any run, and the Corolla (177), where Gemini names the bent plate that holds the radiator. The answer key was not changed.
  - Of the owner's 10 bent cars Gemini found 5, ours 3; Camry, Niro, Sonata and BMW got no sign from either. How the owner knows they are bent is still open.
  - Hit side: from the listing for 23 cars, by Claude's eye for the 10 without one. 33 cars, one run: a rough picture only.
- **The owner's four front-hit checks (24 Dec, the owner's yes, $4.43, `front_checks.py`, rules fixed before): door gap, center or corner hit, engine bay metal, front wheels.** One request a car, a reason and pass / fail / not shown for each, then yes or no for the whole car. 100 front-hit UK teaching cars by chance, 50 S, 50 N.

| | Right of 100 | Says damaged: right | Says fine: right |
|---|---|---|---|
| "Structural damage, and why?" (saved answers) | 64 | 20 of 26 | 44 of 74 |
| **Four checks, Gemini decides** | **71** | 37 of 53 | 34 of 47 |
| Any check fails | 65 | 43 of 71 | 22 of 29 |
| Two or more fail | 66 | 32 of 48 | 34 of 52 |

  - The goal fixed before (at least 6 more right) was met: 22 fixed, 15 broken, so chance is not ruled out. The other goal was missed: a yes is right on 70 of 100, not 85.
  - A fail, how often really S: front wheels 16 of 22, engine bay 15 of 21, door gap 28 of 42, corner hit 41 of 66 (half of the N cars are corner hits too).
  - **Seen only AFTER the run, not proven:** both questions say yes: 19 of 21 right; both say no: 30 of 42 right; they disagree on 37, 19 of them S.
- **Proof on the other 115 front-hit teaching cars (24 Dec, the owner's yes, $5.15, `front_checks.py ... rest`, 48 S, 67 N). Rule fixed before: "don't buy" = the four checks AND the structural question say yes; good if right at least 85 of 100 times. It held, just: 19 of 22 (86).** One wrong car more and it would have failed.

| Front-hit UK cars | First 100 | Other 115 | All 215 (98 S, 117 N) |
|---|---|---|---|
| Structural question alone, right | 64 | 83 | 147 |
| Four checks alone, right | 71 | 81 | 152 |
| Structural says yes: right | 20 of 26 | 23 of 30 | 43 of 56 |
| Four checks say yes: right | 37 of 53 | 26 of 38 | 63 of 91 |
| **Both yes: right** | 19 of 21 | **19 of 22** | **38 of 43** |
| They disagree: S | 19 of 37 | 11 of 24 | 30 of 61 |
| Both no: right | 30 of 42 | 51 of 69 | 81 of 111 |

  - **The four checks alone are no better than the old question** (the 7 cars of the first 100 were mostly chance). Their use is as a second opinion.
  - A fail, really S, all 215: front wheels 25 of 33, engine bay 24 of 34, door gap 49 of 73, corner hit 70 of 127 (not much better than chance).
- **The same rule on all 33 US cars (24 Dec, the owner's wish, $1.27, `us33_checks.py`, rule unchanged from the UK; only the first line of the text says US, and "damaged car" where the hit was not at the front). "Don't buy" (both questions yes) was right on 11 of 13 and finds 11 of the 20 bent cars.**

| US cars | Cars | Don't buy: right | They disagree: bent | Nothing found: straight |
|---|---|---|---|---|
| Hit at the front | 17 (12 bent) | 4 of 4 | 3 of 5 | 3 of 8 |
| Hit elsewhere | 16 (8 bent) | 7 of 9 | 0 of 1 | 5 of 6 |
| All | 33 (20 bent) | **11 of 13** | 3 of 6 | 8 of 14 |

  - Alone: structural 23 of 33 right (yes 13 of 16), four checks 21 (yes 12 of 16).
  - The 2 wrong "don't buy": Tiguan (118) and Model 3 (355), both noted as close calls before any test.
  - Bent with nothing found: QX60 (tiny bend), Jeep, Sonata, Camry, Niro, BMW; the last four are from the owner's 10, whose label nobody has confirmed.
  - 20 of the 33 are bent, so guessing would be right on about 8 of 13. 33 cars, one run: a good sign, no proof.
- **Next, proposed, waiting for a yes:** build the warning into the car report: both questions, about 7 to 8 cents a car.
- **The owner's idea: the opposite question, to find cars that are surely fine (24 Dec, looked at for free, `clean.py`).** 215 front-hit UK cars, saved answers: both questions no: 81 of 111 fine; and all four checks pass: 46 of 63 fine (73 of 100). No airbag and "light damage" on top does not help (37 of 50). Our own model far on the N side on top: 15 of 18. US: 7 of 11 fine. The strict earlier question "do the photos prove it is fine?" said clean on 0 of 24 hard cars.
  - Claude looked at the hit-side photos of the 17 damaged cars that pass everything: on several they show only small outer damage (Audi A1 79626666 a missing headlight, Seat Leon 79132486 almost nothing). So "surely fine" can probably not be read from the photos.
  - Half of our cars are damaged. Where fewer are, the same "all good" is right more often: with 20 damaged of 100, about 90 of 100 (calculated, not measured).
  - **The four checks turned around ("proven good" only if the photos clearly show it), asked on those 63 cars (24 Dec, the owner's wish, $2.80, `clean_checks.py`, rule fixed before: all four proven and "surely clean"; at least 20 cars, 90 of 100 fine). It failed: 0 of 63 cars were "surely clean".** "Probably clean" 45 cars, 35 fine (78 of 100, before 73); "not clean" 18, 11 fine. Proven good: front wheels 42 cars (32 fine), door gap 11 (10 fine), engine bay 9 (6 fine), center hit 2 (2 fine). The door gap was seen only afterwards and 10 of 11 can be chance.
  - **Only the short question, without the checks, yes or no (24 Dec, the owner's wish, $1.85, `clean_only.py`, same 63 cars, same goal): "A buyer wants this car only if its skeleton is surely undamaged. Is it surely clean?" Yes on 1 of 63 cars (fine), no on 62 (45 fine, 17 damaged). Failed too.** The word "surely" makes Gemini say no to nearly everything.
  - **So these questions give a "don't buy", not a "buy for sure".**
- **Ten forms of the question, round 1 (24 Dec, the owner's idea and yes, $13.16, `ten_forms.py`; texts, cars and rules fixed before).** 30 front-hit UK teaching cars by chance (15 N, 15 S). +1 for a right buy or don't buy, -2 for a wrong one, not sure 0; the best 3 go on to 62 other cars (31 and 31).

| Form | Points | Buy: right | Don't buy: right | Not sure |
|---|---|---|---|---|
| **9 examples (6 cars with the real answer shown first)** | 8 | 15 of 22 | 7 of 7 | 1 |
| **8 bet (win 100, lose 300, or pass)** | 6 | 7 of 8 | 1 of 1 | 21 |
| **1 traffic light** | 2 | 6 of 6 | 2 of 5 | 19 |
| 10 grade 1 to 5 | 1 | 4 of 5 | 5 of 8 | 17 |
| 4 parts list | 0 | 2 of 3 | 6 of 9 | 18 |
| 5 crash replay | -2 | 12 of 17 | 2 of 5 | 8 |
| 6 left against right | -4 | 5 of 7 | 9 of 16 | 7 |
| 7 two opinions | -5 | 7 of 13 | 2 of 3 | 14 |
| 2 how deep | -10 | 8 of 14 | 6 of 12 | 4 |
| 3 why written off | -12 | 9 of 17 | 7 of 13 | 0 |
| Today's rule (both say no / both say yes) | 8 | 10 of 13 | 6 of 7 | 10 |

  - Ten forms on 30 cars: some look good by chance. Only round 2 counts. Seen afterwards: grade 1 or 2 together would have been fine on 10 of 11.
- **Round 2 (25 Dec, the owner's yes, $8.66): no form won by the rule fixed before.** 62 other cars, 31 N and 31 S.

| Form | Points | Buy: right | Don't buy: right | Not sure |
|---|---|---|---|---|
| 8 bet | 8 | 12 of 15 (80, needed 85) | 2 of 2 | 45 |
| 1 traffic light | 0 | 9 of 14 | 7 of 10 | 38 |
| 9 examples | -12 | 24 of 42 | 12 of 18 | 2 |
| Today's rule | 7 | 23 of 34 | 10 of 12 | 16 |

  - The green light (6 of 6 in round 1) and the examples (7 of 7) were chance.
  - **Seen only AFTER the run:** a car where today's two questions both say no AND Gemini bets that the skeleton is fine: 12 of 14 fine, with round 1 19 of 21. The two questions alone: 33 of 47. It names 19 of the 46 fine cars.
- **Proof of "both no AND bet fine" (25 Dec, the owner's yes, $2.30, `bet_proof.py`, goal fixed before): it failed.** 61 unused front-hit cars where both questions say no (45 fine, 16 damaged): bet fine 29 cars, 21 fine (72 of 100, needed 85); no bet 32 cars, 24 fine (75). The bet says nothing on these cars; 19 of 21 was luck.
- **"Buy for sure" is closed (12 forms of the question, about $28.80 in all, 25 Dec).** Where Gemini finds nothing, about 3 of 4 cars are fine, and no question split them further. Do not suggest more forms with the same photos.
- **The owner refused a "don't buy" report (25 Dec): the goal is only whether the frame is bent.** Nothing was built into the car report. What is open: `HANDOVER_frame_bent.md`, "Not tried yet".
- The learning cars have clear damage only (unclear ones were taken out), so real life will be worse.
- The comparison of the left with the right corner was started and stopped: the owner did not mean that.

**Car parts model (the owner's idea, 24 Dec 2026, TIPSv2, $0): works technically, no gain.** `areas.py`, `cut.py`, `train_parts.py` in the same folder. TIPSv2 finds the parts without any further download (its small areas put into groups, groups named by eye): hood, nose, fender, wheel, doors at the front; bumper, tailgate, side panel, wheel, doors at the rear. Checked by eye on 32 cars, fits well. Every part was cut out of the large photo and turned into its own numbers. 324 fair cars, average of 6 cuts:

| What the model sees | S found of 168 | False alarms of 156 | 30 clearest S right | S ranked above N, of 100 |
|---|---|---|---|---|
| Whole photos of the hit part + close-ups | 111 | 58 | 27 | 73 |
| Parts, all together | 119 | 61 | 25 | 74 |
| Parts, each on its own | 107 | 67 | 22 | 64 |
| Whole photos + parts | 114 | 60 | 27 | 72 |

Front hits, one part alone (100 S, 129 N), S ranked above N of 100: nose 71, doors 71, wheel 69, hood 68, fender 62; whole photos 72. The cut-outs overlap, so "doors" often shows the fender and its gap too.
- Two models, whole photos, hit part, parts: all land at 72 to 74. **More ways to feed the same photos will probably not help.** Left to try: more cars (still rising, see above) and training the last layers of the big model itself.
- Three more cars with painted marks were found and left out: 71565566 (S, blue X), 77155666 (S, blue P), 79720136 (N, "Repair"). The search was rough, there may be more. They are now in `writing_on_paint.json`, so the counts above with 327 cars still held them.

**After the first results (owner, 24 Dec):** try a second model that cuts each photo into car parts (hood, door, bumper and so on) and compare both on the same learning cars.

## The plan, once photos and permission are there

1. **Check the first 10 cars** before the owner collects 300: right photos, clear mark, photos from before the repair.
2. **Collect about 300 cars**, half marked yes, half no. **In pairs: the same model in both halves** (see Traps). Cars without a separate steel frame first: Camry, RAV4, Corolla, Elantra, Tucson, C-Class. No pickups, no Jeeps.
3. **Split by car, never by photo:** 200 to learn, 100 to test. Fix the split before the first training and keep it. The same VIN must not be on both sides.
4. **Model:** DINOv2 (Apache 2.0, business use allowed) turns each photo into numbers. It stays as it is. Only a small last step is trained: all photos of one car in, one yes or no out. DINOv3 has its own license, read it before use. I-JEPA is not for business use.
   **Input: photos plus what the auction page says (the owner's idea, 2026-12-23):** where the damage is (`primary_damage`, `secondary_damage`), whether it runs and drives, airbags, mileage. The paper names this as its next step too. Test with and without, on the same cars. Gemini already gets these fields from `listing.json`. They are input, never the answer: "Front end" says where, not whether the frame is bent. The government cases have the side of the hit as well, but written by trained people; Copart itself says not to rely on its damage codes.
5. **Set the border between yes and no on the learning cars only.** Then run the 100 test cars once.
6. **Compare on the same 100 cars** with "always no" and with the program we have now.
7. **Then our own 17 US cars** with known answers (list below), as a look at real US auction photos. Only 3 of them are yes: too few to prove anything.

**Stop rule:** fewer than about 6 of 10 bent cars found on the 100 test cars, or many false alarms: stop and tell the owner. Claude's guess before any training: about 7 of 10 found, about 2 of 10 good cars called bent. This is a guess, nobody has measured it.

**Tell the owner the result in counts:** found, missed, false alarms. No percentages from the model in the report.

## "Little damage, drives, and still at the auction: so it must be the frame" (the owner's idea, 2026-12-23)

Counted on our learning cars, crash cars with `full` coverage, no AI, $0. "Bent" = the report confirms bent metal of the skeleton, not "needed the machine". Outside parts counted from the reports, not from photos. car_083 counted as not bent.
- At most 4 outside parts broken and "Run and Drive": **6 of 13 bent.**
- All other crash cars: **6 of 14 bent.**
- The other reasons in the first group: fired airbags (car_249 Pilot: nothing broken outside but a wheel, bill higher than its value, frame fine), broken wheel and axle parts, or only small front parts.
- So the sign alone does not decide, but something hidden is likely. Give the model all of it: photos, damage text, airbags, drive status, bill. **The government cases have no auction page**, so this idea needs auction data (Copart UK or our own cars).

## Is there a sign in our reports that says "bent"? (2026-12-23, all cars, $0)

The owner asked for this on all cars, **the locked ones included**. A script read `final_test_cars/*/report.json` and printed totals only; no single locked car was shown to anyone. The locked cars stay locked for everything else. If the bent-frame model is ever tested on them, remember that these totals are known.

Crash cars with `full` coverage: 27 learning (12 bent), 31 locked (10 bent). "Bent" = confirmed bent skeleton metal found by a word search in the part names, checked by eye on the learning cars only, not on the locked ones. It does not mean "needed the machine".

About 30 signs were tried: place of the hit, airbags, which outside parts broke, how many, wheel parts, kind of car, drives or not.
- **No reliable sign.** 12 of 30 pointed the other way, or disappeared, on the locked cars.
- The strongest was "pickup": 11 of 18 bent, other cars 11 of 40. With shuffled answers, a sign this good turns up in 32 of 100 tries, so it can be luck. Pickups also have a separate frame that people talk about more. The owner does not import pickups.
- Weaker, same direction in both halves: broken radiator support (9 of 16 against 13 of 42), broken hood (10 of 20 against 12 of 38).
- A tiny model on all signs together: learned on the learning cars, tested on the locked ones, 21 of 31 right. Always saying "not bent" gives 21 too. It found 4 of 10 bent cars with 4 false alarms.
- **What this does not test:** the photos. The reports list broken parts, not gaps, angles or how the car stands. So it says a list of parts is not enough; it says nothing about what a photo model can find.

## Traps

- **"Looks bad" is not "bent".** If all yes cars are wrecks and all no cars have scratches, the model only learns that. Both groups need light and heavy hits. Report the light hits separately.
- **Learning the kind of car instead of the damage (the owner saw this, 2026-12-23).** If most S cars are SUVs, the model may answer "SUV = bent". Three protections:
  1. **Collect in pairs:** for every S car one N car of the same model, about the same age, hit in the same place. Look at the S and N counts per model before collecting.
  2. **Cheat test:** train a tiny model that gets only the model, body type, year and place of the hit, no photos. The photo model must clearly beat it. If not, it has learned the kind of car.
  3. **Report per kind of car:** SUVs and sedans separately, S and N separately. It must tell S from N among SUVs alone.
- **Shortcuts:** the yard, the photo size, a watermark or the number of photos may differ between the groups. Check that these alone cannot tell yes from no.
- **Cars that show nothing** (the Jeep) will be missed. More photos do not help there.
- **British photos, US use:** other yards, steering wheel on the right. That is why step 7 exists.

## What we have on this Mac

- M1 Pro, 32 GB memory, about 30 GB free. No PyTorch or similar installed. Should be enough to train the last step and to run the model on the normal processor, a car in seconds. **Not measured.**
- For clients later: a server without a GPU. The server of the apartment project may have room, not checked.
- Put the training in its own folder with its own Python environment. Leave `src/damage_estimator/` alone until the model has passed its test.

**Our cars with photos** (`data/cars/`, car_270 and car_273 in `data/set_aside/`), straightened on the machine:

| Answer | Cars |
|---|---|
| Yes | car_202, car_214, car_274 |
| No | car_003, 007, 078, 083, 118, 176, 177, 188, 197, 249, 262, 270, 273, 355 |
| Not known | car_253 |

- Same list as data: `straightened_on_the_machine` in `data/hand_check/body_metal_truth.json`.
- "No" means the report names no pulling. Only the Accord (owner) and the Audi (2 of its 19 video texts) were looked at again.
- car_197 had a small bend, squeezed back without the machine. For the question "skeleton damaged?" it would be a yes, and so would others: make a new list if the owner chooses that question.
- These US photos have no clear right for training. Use them to test only.

## Three more cars that were straightened on the machine (found 2026-12-23)

Found by searching the saved video texts of all learning cars. Minutes and details: `data/hand_check/body_metal_truth.json`. **No photos saved yet, never run.**
- **car_105 Honda Civic Type R 2021:** the only new one built like the cars for Georgia (no separate frame). With the Forester that makes two. Best next car to test.
- car_517 Ford F-150 Raptor 2023 and car_206 Silverado 2500HD 2021 (bent by a fire): separate frame, they teach little for Georgia.
- The reports do not say "on the machine" for these three. The search of the texts found them, so do the same before calling any car a "no".

## Rules

- **Never open `../final_test_cars/`.** It is the blind test for the very end.
- Do not change `report.json` or `report.md` without the owner's yes. Known open point: car_083 says "rear frame rail bent", the video later says the rails are straight.
- Do not fetch photos from bid.cars or Copart. YouTube texts: when it says "too many requests", wait, do not push.
- Ask before each new piece of work: what you will do, what it costs, what stays untouched. Downloads and paid runs need a yes.
- Write to the owner in very simple words. One thing at a time, no big tables, no collages.
- Never answer a buyer with "have it checked".
