# Car damage data for a repair-cost AI: instructions for an AI

## Goal
The owner is starting an AI car-import company in Georgia (the country). It buys damaged cars at US auctions (Copart, IAAI) and ships them to Georgia. The first product is a calculator. You paste an auction lot link, and it estimates the import cost and the repair cost. The repair estimate is the most valuable part.

Structured repair invoices practically do not exist in Georgia. So the training data is built from real rebuilds instead: **auction listing (photos + description) as input → the real list of damaged parts and repairs as the answer.** The real damage comes from YouTube videos where people rebuild auction cars. Each car is tied to its auction listing by VIN.

Focus on cars that are popular in Georgia: Camry, RAV4, Corolla, Prius, Hyundai (Elantra, Tucson, Santa Fe, Kona), Kia, Mercedes (C, E, GLE, GLC), BMW X5, Lexus (ES, RX, NX), VW Jetta, Subaru, Mazda CX-5, Tesla Model 3/Y. The owner rejected sports cars, pickups, Dodges, exotics and big luxury SUVs as low priority.

## Stage (2026-12-23)
**Taking over? For our own model that finds bent cars, read `engine/HANDOVER_training.md` first (waiting for photos and permission).** For the parts under the metal, read `engine/HANDOVER_internal_parts.md`. Outside damage is done for now.

1. **Done:** 111 cars have a damage report and a VIN-matched auction lot. They are split into a training half and a blind test half.
2. **Paused:** finding more cars. The yield was about 5 usable cars per 100 videos checked.
3. **Next, not started:**
   - Get the auction listing photos and descriptions for the 111 VINs from a source that permits AI training (see "Listing photos" below).
   - Then develop the calculator.
4. **Started 2026-12-22:** `engine/`, the first damage assessment. Damage only: the owner said no repair costs for now.
   - The owner chose Gemini and the same structure and settings as their other project, `~/Desktop/apartment-estimator`. Keep the two alike.
   - **Photos are the main evidence.** Never assess a car without its auction photos; the program refuses it. Do not write a fixed share ("90%") or rigid evidence rules into the prompt: the owner wants Gemini to judge for itself.
   - **The owner renamed the folders on 2026-12-22, which also swapped the halves:** `learning_cars/` is the old `test_cars/`, `final_test_cars/` is the old `training_cars/`. Older notes and the statuses in `analyzed_youtube_videos.csv` still use the old names.
   - First 5 cars assessed with photos: car_003, car_007, car_078, car_176, car_177 (`engine/data/cars/`). The owner saved the photos by hand. Pick whole-repair cars (`coverage` = `full`) for tests.
   - Compared 7 Gemini models on them, one run each. Confirmed parts found, of 53, and cost per car: Neon 33 ($0.42), Hydrogen 31 ($0.15), Carbon 31 ($0.31), Argon 30 ($0.21), Helium 28 ($0.23), Flash 3.8 25 ($0.04), Flash-Lite 3.5 23 ($0.015). Results: `engine/data/assessments/` (Flash) and `engine/data/assessments_by_model/`. Hydrogen is the suggested model until the results are good, then try Flash again. `.env` says Hydrogen since 2026-12-23 (the owner said yes).
   - Severity counting (areas, not parts) and scoring were changed after those runs. A longer prompt was tried once on Hydrogen: still 30 of 49 areas, so the owner had it taken out (copy in `engine/data/prompt2_2026-12-22/`).
   - Visible and hidden damage as separate questions (`split.py`, `--split`), the owner's idea: tried once on Hydrogen, 28 of 49 areas, 30 extra. No better, off by default.
   - Damage patterns from 44 other learning cars as hints (`patterns.py`), the owner's idea: tried once on Hydrogen, 28 of 49 areas, 24 extra instead of 38. No missed area was found through them. Off by default. The 5 tested cars must stay out of the patterns.
   - 10 more learning cars run on Hydrogen on 2026-12-22, old way and patterns (`engine/data/assessments_by_model/new10-hydrogen-*`; car_118, 188, 197, 249, 253, 262, 270, 273, 274, 355; $2.79). Old way 49 of 83 areas, patterns 50. The patterns make no real difference: leave them off.
   - Hidden-damage check (`hidden_check.py`, `--check-hidden`): run once on 13 cars on Hydrogen, $2.12. The list of parts did not get better (78 of 117 areas, same as the old way). The frame verdict is useful: "likely" on all 6 cars with real frame or body damage and on 2 without. Suspension: 4 likely, 2 possible, 1 missed, no false alarm. The electronics verdict is useless ("likely" on all 13). Off by default.
   - Closer look (`photos.closer`, `--closer-look`): run once on the 8 test cars on Hydrogen, $1.74. 48 of 68 areas, the same as the old way ($1.16), and it took a deployed airbag for a plastic sheet. Off by default.
   - Each photo alone, then all together (`one_by_one.py`, `--one-by-one`), the owner's idea: run on 2 cars, 14 of 19 areas against 12, about twice the price. Not proven, and the owner finds it too expensive. Off by default.
   - The old way plus one collage of all photos (`photos.collage`, `--collage`), the owner's idea: run on the 8 test cars, 49 of 68 areas against 48. No real difference, off by default.
   - **All photo and prompt ideas so far land at 48 or 49 of 68 on the 8 cars.** Do not suggest more ways to feed the same photos.
   - **Test cars now (owner, 2026-12-22): only 8**, car_118, 188, 197, 249, 253, 262, 274, 355. Old way 48 of 68. Do not run the first 5 cars any more.
   - **Hand-checked result (2026-12-22), old way, the 8 test cars:** 80 real parts, 45 caught, 13 partly, 22 missed; 90 extras (26 real, 12 wrong, 52 can't tell). Page: `engine/data/damage_report.html`. The automatic "of 68" area scores are too generous: they matched different parts of one area.
   - **Two lists** (`possible.py`, `--inside`), the owner's idea: damage seen in the photos, plus damage guessed from a visible sign. No percentages from the AI (owner). The first version was a long list: 372 guesses on the 8 cars, 67 right, 60 of 80 real parts named. Now a guess needs a photo and a sign: 33 guesses, 20 right, 43 of 80 named, $0.67. Part of the normal way since 2026-12-23. The short-list page also shows two big warnings (frame, wheels) from the saved hidden-damage check: frame 4 right, 1 too strong; wheels 3 right, 2 missed. Replaced by `big_warnings.py`. Pages: `engine/data/damage_report_two_lists.html` (long list), `engine/data/damage_report_short_list.html`.
   - **Normal way for every car (owner, 2026-12-23): guesses plus second look** (`possible.py`, `second_look.py`), both on by default; `--no-inside` and `--no-second-look` turn them off. The second look sends the finished list back with the photos and crosses out wrong entries. On the 8 test cars, second run, Hydrogen: before 97 right and 28 wrong, after 92 right and 9 wrong; of 80 real parts 40 right, 7 half, 33 missed. About $0.30 a car. Page: `engine/data/damage_report_second_look.html`. Tested only on Hydrogen, and not yet on a real car in one go.
   - **Seat belt rule (owner, 2026-12-23):** any fired airbag brings one entry "seat belts", in code, no AI (`possible.with_belts`). With it: 93 right, 9 wrong; of 80 real parts 43 right, 6 half, 31 missed. Page: `engine/data/damage_report_belts.html`. The owner does not want a rule that adds the seat airbag.
   - **Two big warnings (2026-12-23):** "frame probably bent" and "parts behind a wheel probably broken", with the place, in code, no AI (`big_warnings.py`, normal way). On the 8 cars: wheels 5 right, 0 missed; frame 3 right, 1 too strong, 1 missed; no false alarm. Shown on `engine/data/damage_report_belts.html`.
   - **"What is missing?"** (`missing.py`, `--add-missing`): tried once on the 8 cars, $0.82. It added 2 right parts, 2 wrong ones and 5 that were already said. Fair misses outside and in the cabin 2 to 1, made up 1 to 3. The owner decided: it stays off.
   - **What usually breaks behind a hit wheel** (`behind_wheel.py`, the owner's idea, 2026-12-23): counted from other learning cars, no AI. On 6 wheel warnings it said 10 broken parts, 10 were real, but only 1 wheel was exactly right. Not switched on yet: wait for the owner.
   - **Body metal** (`body_metal.py`, the owner's idea, 2026-12-23): welding, Frame Straightening Machine or nothing, run once on the 8 cars, $0.51. Welding 2 right, 1 missed, no false alarm, but the normal list already shows the same for free. Bench: "not needed" on all 8, 2 missed. Not in the normal way.
   - **Never answer "have it checked" (owner, 2026-12-23).** The buyer must know before ordering, because the lines at the welder and the Frame Straightening Machine are months long. Say yes or no. Built the same day (`workshop.py`, normal way, free): a welded piece to replace = welder yes; a bent frame rail, pillar or apron in a photo = Frame Straightening Machine yes; otherwise no. **A crooked wheel is no sign for the machine** (the owner doubted it; body bent on 6 of 13 crash cars with broken wheel parts, 6 of 14 without). On the 8 cars the machine is no everywhere, so the Forester is missed. On 15 cars 13 of 14 right, but always saying no gives the same: only the Forester needed it. A broken radiator plate is no sign either (4 false alarms). Then run on 3 more cars (car_214, 202, 083, $0.91); the Audi (083) was only held on the machine for welding, not straightened: **machine found on 0 of 3 cars in all, so its "no" means nothing**; welder found on 3 of 5, no false alarm. Other ways to find a bent frame before buying: see the notes; the insurer's estimate does not help, and the owner refused a paid look from below (not worth it for clients). **Decided 2026-12-23: the owner collects photos with marks (straightened or not), then we train our own small model; plan in `engine/HANDOVER_training.md`.** Each answer says what for, where and why, at the top of the report. See the notes, "Yes or no before buying". Use the name "Frame Straightening Machine" (owner).
   - **Always tell the owner in plain words what you will do, what it costs and what stays untouched, and ask before each new piece of work (2026-12-23).** Finish outside damage first; parts under the metal only when the owner says so.
   - **The owner wants the 8 cars improved first, other cars later (2026-12-23).**
   - **Claude instead of Gemini** (owner's idea, 2026-12-23): fresh Claude helpers in the app judged the 8 test cars with the same four prompts, no API. Claude 104 right and 20 wrong, of 80 real parts 44 right, 5 half, 31 missed; Gemini 92 and 9, 40/7/33. One run, no clear winner; the program stays on Gemini. Page: `engine/data/damage_report_claude.html`.
   - **Seven mistakes in our own reports** were found by checking the 8 cars against the video texts (listed in the notes, 2026-12-23). `report.json` is not corrected yet: wait for the owner's yes.
   - **Drawings of the car's inside** (owner's idea): looked up on 2026-12-22. Tesla's manuals are open to read, but their terms allow only repair of Tesla cars, no copies or derivatives. The owner says our use is repair and wants a small private test. The owner saves the pictures by hand; Claude does not copy them. Before customers use it, get Tesla's written consent. Code: `drawings/` in a car folder, used only for the question about damage inside, whenever the folder has any; no paid run yet. Never use a drawing that marks only the broken part: it gives the answer away. Details in the notes.
   - **Seven parts taken out of the reports (owner, 2026-12-23):** no photo shows them, or they happened later (Odyssey front bumper and tire, QX60 windshield, Pilot tires and sun visor, Model S hood, Accord mirror cover). Kept in `engine/data/removed_report_parts.json`. 73 real parts are left of 80. The normal way with the belt rule now: 43 right, 6 half, 24 missed; 93 named right, 9 wrong. Numbers "of 80" and "of 68" above are from before. Take out more only when the owner says so.
   - **Counting (owner):** the 8 reports cover the whole repair, so a guess that is not in the report is wrong, unless a photo shows it.
   - **Write to the owner in very simple words**, without car terms where possible.
   - **Start here:** `engine/HANDOVER_internal_parts.md` (2026-12-23) says where we stand and what comes next: the parts under the metal, on the 8 cars. `engine/NOTES_2026-12-22.md` has all results, the owner's decisions and the open points.
   - Photo size made no difference so far: Gemini uses about the same number of tokens per photo whatever its size. The closer look on larger photos did not help either, so do not ask the owner for larger photos.
   - **Set aside for now (owner, 2026-12-22), needed later:** car_270 (Kia K4, flood) and car_273 (Acura Integra, engine damage that photos do not show). Photos and results are in `engine/data/set_aside/`; the cars stay in `learning_cars/`. Without them the 8 cars score 48 of 68 (old way).
   - The damage reports are incomplete: they hold only what the video says. Damage the AI named that a report lacks was checked against the photos (`engine/data/photo_check.json`), and the score uses it. Do not count an extra as wrong without looking.
   - **Paid runs:** the owner is cost-sensitive. Give the likely and the highest cost, and wait for a yes.
   - It needs the Google login (`make login`, shared with apartment-estimator) and photos saved as files. The bid.cars photo links are behind a bot check (tried once with the owner's yes, blocked): do not fetch them.
   - Tune it on learning cars or new cars. It refuses final test cars without `--blind-test`; use that only for the final test.
   - **No severity in assessments or scores** (owner, 2026-12-22): the cost will come from the damaged parts, so a light/moderate/heavy label adds nothing. `severity.py` stays only as the rule that sorted the cars into halves. Do not change it.

## What is in this folder
| Item | What it is |
|---|---|
| `analyzed_youtube_videos.csv` | Every YouTube video already looked at (4,092). Check it before analyzing any video, so no work is repeated |
| `learning_cars/` | 56 cars to train and tune the AI on. One folder per car, plus `index.csv` |
| `final_test_cars/` | 55 cars for the final blind test. One folder per car, plus `index.csv` |
| `engine/` | LangChain + Gemini project: first damage assessment from listing, VIN and photos. How to run it: `engine/README.md` |
| `Makefile` | Its commands: `make` lists them |
| `CLAUDE.md` | This file |

Everything else was removed on 2026-12-22. That includes the old car-checker app (built on myauto.ge), the research notes, the scripts and the transcripts of unused cars. It is all in the macOS Trash, in the folder `car-checker old files 2026-12-22`.

## One car folder
- `report.md`: readable report. It has the vehicle, VIN, auction lot, sale date, yard, title, mileage, set, car type and severity. It also has the YouTube links, and every damaged part with a link to the moment in the video.
- `report.json`: the same as data. Main fields:
  - `vin`, `auction_listing` (auction, lot, sale_date, location, title_type, match, why, listing_url, copart_lot_url, listing_photos)
  - `videos`, `loss_type`, `impact_zones`, `airbags`, `mileage`, `coverage`, `costs`
  - `external_damage`, `cabin_damage`, `hidden_damage`: lists of parts
  - `confirmed_undamaged`
- `listing.json` (learning cars, 55 of 56; car_727 has none, its page was a 404): the auction listing in one fixed form (`car-input v1`): identity, auction, condition, photo links. This is the AI's input. `null` means the listing did not say. Leave out `not_for_ai_input` (sale status and history) and `provenance` when giving it to the AI. `airbags_equipped` is what the car was built with, not what deployed. Parsed on 2026-12-22 from pages the owner saved (`results.jsonl`); photos are links only, and training rights are not cleared. `learning_cars/listings.csv` is the same as one table.
- `transcript.txt`: full video transcript with timestamps. Since the folders were swapped, only the final test cars have them. They hold the answers: do not read them while building.

A damaged-part item has these fields:
- part, position, damage, `action`, `cause`, `certainty`, `timestamp`, `evidence_url`
- `action`: replace, repair, repaint, reset, clean, remove, refit, none or unknown
- `cause`: collision, flood, fire, theft, vandalism, prior_repair, wear, modification, mechanical_failure, transport_or_yard or unknown
- `certainty`: confirmed (said or shown) or suspected

`coverage` says how much of the repair the videos show:
- `full`: the whole repair
- `partial`: part of the repair
- `first_look`: only the arrival walk-around
- `no_usable_speech`, `not_a_rebuild`: the report has no damage items

`auction_listing.match`:
- `confirmed`: the VIN is spoken in the video, or mileage, date and photo fit plus one more detail (yard, title type, value or damage)
- `strong`: mileage, date and color fit and no other car fits, but nothing unique proves it. Only car_725 is strong.

## Training and blind test
- The halves have the same mix of car type, severity, loss type and coverage:
  - Car type: sedan/hatch, SUV/van, pickup, sports/performance.
  - Severity: light, moderate, heavy.
  - Loss type: collision, flood, fire, theft, hail, rollover.
- Severity is a rough rule computed from the report:
  - `heavy`: structural damage (frame, rails, pillars, subframe, quarter panel, roof) together with airbags or 8+ replaced parts; or 12+ replaced parts; or a rollover.
  - `light`: 5 or fewer replaced parts, with no structural, airbag or powertrain damage.
  - `moderate`: everything else.
  - It undercounts flood cars, where the engine risk is not a replaced part.
- **Keep the test half blind.** Never use test reports as examples, prompts, few-shot samples or tuning data, and do not read them while building. Run the AI on test listings only at the end, then compare its answer with `report.json`.
- The split is frozen: never move a car between halves.
  - A new car goes to the half that is short of its car type + severity group.
  - Cars filmed in the same videos stay in the same half (car_094 and car_094b, car_355 and car_355b, car_001 and car_001b).
- Every car must have a damage list. A car without one (no usable speech, not a rebuild) is useless: there is nothing to check the AI against. The 4 such training cars (car_005, car_006, car_216, car_400) were moved to the Trash on 2026-12-22, into `car-checker old files 2026-12-22/training cars without a damage list`.

## Listing photos (the AI's input)
The AI needs each car's auction photos and damage description. Get them by VIN or lot number, only from a source whose terms allow AI training. **The owner picks the source, and approves any account or payment.** Checked on 2026-12-22, no source with training rights found yet:
- **Copart membership does not give training rights.** Its Image and Data License (May 2024) covers photos and data, only for members, only to market Copart vehicles on their own website. It bans scraping and derivative works. Any other use needs a written agreement with Copart.
- **IAAI terms of use** ban automated extraction, storing or making derivatives of its content without written permission, and putting auction sales data into used-vehicle pricing tools.
- **Data APIs** give access, not photo rights. Best technical fit: apiauctions.io (sold lots by VIN or lot, photo links, $0.01 per request, $25 minimum, 10 free requests). Public demo tried on 5 of the oldest training cars on 2026-12-22: 4 found with the same sale date and auction as ours (car_728, car_082, car_162, car_155), car_189 from September 2019 missing. Whether the old photo links still load is not checked; that needs an account. Apibara keeps only about 1 year of history (33 of our 115 cars). auctionsapi.com has a sold archive but no public price. The Rebrowser datasets start on 2025-11-16.
- **Live Copart cars (for the calculator, not for training):** Copart's official CSV Sales Data, updated every 15 minutes, open to Copart members. Its license lets a member with an import/export website show those cars and photos to market them: own website only, photos unedited, source credited, data taken only from the CSV. Apibara is the fallback for pasted links and IAAI (500 free requests a month, then $25), but it grants no photo rights.
- **Live IAAI cars:** no such license found. Showing or reusing its data needs written permission from IAA.
- **Cleanest long-term source:** the owner's partner's own photos and repair records of cars they import.
- **autoauctionhistory.com:** its rules forbid using its content for AI training. Use it only to look a car up (VIN, lot, date, yard, mileage range). Never save its photos or copy its pages in bulk. `listing_url` in the reports points there for look-ups only.
- **bid.cars and autobidcar.com:** they show a "verify you are human" check. Never open them or try to get past the check. A bid.cars link the owner pastes is text only. The VIN and lot are usually in the URL.
- **poctra.com:** hCaptcha. Leave it alone.

## Rules for adding cars (if the hunt restarts)
- **Do not guess a VIN.** "not found" is a good answer. A wrong match damages the training data.
- **Approvals:** ask the owner before creating any account, paying for a report or downloading a video.
- **YouTube:** read captions only, with `yt-dlp --skip-download --write-auto-subs`. If YouTube says "Sign in to confirm you're not a bot", wait it out. Never bypass it and never use cookies.
- **Saving:** save nothing until the owner says so. Show the owner the new matches first; they reject cars that are not Georgia-popular.

## How a car was found and matched
1. **Find a rebuild video:**
   - Search YouTube for a 2019+ model plus "Copart", "IAAI", "salvage" or "rebuild" (for example `yt-dlp --flat-playlist "ytsearch30:2021 rav4 copart rebuild"`).
   - Skip every video already in `analyzed_youtube_videos.csv`.
2. **Get the clues from the captions:** year, model, trim, color, mileage on the odometer, auction house, state or yard, sale date (before the first video), damage, and any VIN or lot said aloud.
3. **Search autoauctionhistory.com** by make, model and year:
   - Use a tight mileage filter.
   - Use sale dates from about 4 months before the first video up to its upload date.
   - Example: `https://autoauctionhistory.com/automobile/toyota/tundra/2023/?odometerMin=50&odometerMax=100&dateFrom=2023-02-13&dateTo=2023-06-13`
   - Compare color, damage side and wheels with the video thumbnail (`https://i.ytimg.com/vi/<video id>/hqdefault.jpg`).
4. **Open every listing of the best VIN** (`https://autoauctionhistory.com/search/?vin=<VIN>`). Cars are often resold. Use the last sale before the first video, at the auction house named in the video.
5. **Write the damage report** from the transcript, only what is said or shown. Use the fields above, and give each part a timestamp in the video.

## `analyzed_youtube_videos.csv`
Columns: video_id, url, title, channel, published, car_id, vehicle, status, note.

| status | Meaning |
|---|---|
| `used: training_cars` / `used: test_cars` | In the dataset. `note` is the car folder |
| `rejected` | The owner removed the car. `note` gives the reason: UK car, never sold at a public auction, not pinned to one lot, not a Georgia-popular type, or similar |
| `captions read, no damage report written yet` | 380 cars whose captions were downloaded, but no report was written. These are the main leads if the hunt restarts. `note` says the content type (rebuild, yard walk-around, mixed). The transcripts were removed, so download the captions again |
| `captions read, not used` | Checked in the December 2026 hunts: no auction match, too few clues, or the wrong car type |
| `skipped` | No captions, bought from a dealer, event or show, motorcycle, video game, wrong year and similar |
| `title screened only` | Seen in search results and passed over by title. The captions were never opened |

**Leads not followed up:**
- The Auto Auction Rebuilds channel has about 800 yard walk-around videos. Only 140 have been scanned; they are listed as `captions read, not used`.
- Video 3BsLjrGwvXw: a 2021 Lexus ES 350 with 42,899 mi on the dash, filmed 2023-04-27, not looked up yet.
