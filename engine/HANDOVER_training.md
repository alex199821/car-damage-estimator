# Handover: our own model for bent cars (2026-12-23)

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

NHTSA sends trained people to crashed and towed cars. They photograph and measure them, about 3,000 crashes a year. From the [2017 manual](https://lindseyresearch.com/wp-content/uploads/2019/11/Crash-Investigation-Sampling-System-2017-Analytical-User%E2%80%99s-Manual.pdf):
- **`ENDSHIFT`, yes or no: "the impact resulted in the shifting of the end structure"** (manual page 92, per hit). This is what happened to the Forester (front pushed sideways) and the Jeep (frame end bent sideways). A person who saw the real car wrote it down.
- `WBLEFT` and `WBRIGHT`: distance between front and rear wheel after the crash, left and right, in cm (pages 142 to 144). A difference can also come from broken wheel parts.
- `DAMAPILLAR`, `DAMBPILLAR`, `DAMCPILLAR`: damage to the roof posts (same table, page 78). Together with `ENDSHIFT` this comes close to "skeleton damaged".
- Also depth of the damage and how far the cabin was pushed in.

US cars, and photos much like the auction photos (see the paper below). **Not every bent frame is an end shift, and an end shift does not say "machine".**

**Not known yet:** how many cars have `ENDSHIFT` = yes, whether later years still have the field, and whether the photos may be used in a commercial product. NHTSA's pages refuse programs (403), do not push. Places: https://crashviewer.nhtsa.dot.gov/ (viewer), help desk NHTSACrashDataSupport@dot.gov. The paper above calls the data openly available.

**Suggested next step:** the owner opens the viewer and looks at a few cars, or allows a download of the tables only (no photos), to count the yes cars.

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

## Permission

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
