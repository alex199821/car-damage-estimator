# damage-estimator

First damage assessment of a US auction car (Copart, IAAI) from its listing, VIN and photos. Damage only, no repair
costs. Built like apartment-estimator: Gemini through LangChain, the same settings, plain code around it.

## Setup

```bash
uv sync
cp .env.example .env    # AI_MODEL=google_genai:gemini-4-hydrogen, and either GOOGLE_API_KEY
                        # or GOOGLE_CLOUD_PROJECT (Vertex AI, after `make login` in the folder above)
```

## Run

```bash
uv run python -m damage_estimator.assess data/cars/my_car   # assess one car, or several (about $0.30 a car on Hydrogen)
uv run python -m damage_estimator.score                     # compares learning cars with the real damage, free
uv run python -m damage_estimator.model                     # checks the model connection
uv run pytest                                               # no network, no model calls
```

## Add a car

1. Copy `data/cars/_template` to `data/cars/<name>`.
2. Fill in `listing.json` from the auction page. Leave `null` where the page says nothing. If the page hides the end of
   the VIN, write `*` for each hidden character.
3. Save the auction photos in `photos/` (JPG, PNG or WebP).
   Being tried: drawings of the undamaged model in `drawings/`. If there are any, the question about damage inside gets them.
   Check that you may use them.

The result goes to `data/assessments/<name>/`: `assessment.md` to read, `assessment.json` as data. Photo links in the
listing are never opened: bid.cars has a bot check.

## How it works

The normal way since 23 Dec 2026 (the owner's decision) is four requests per car: read the photos, list the damage, guess
what is broken inside, check the finished list. `--no-inside` and `--no-second-look` leave out the last two. Everything
marked "being tried" is off.

| File | What it does |
| --- | --- |
| `listing_source.py` | Reads a car folder: `listing.json` and `photos/`, nothing else. Refuses blind-test cars |
| `vin.py` | Factory facts from the VIN (free NHTSA decoder) and conflicts with the listing |
| `photos.py` | First look: what each photo shows. Gemini gets only the photos. Being tried: enlarged sections (`--closer-look`), a collage of all photos as an extra picture (`--collage`) |
| `assessor.py` | The list of damaged parts. Photos are the main evidence, listing and VIN facts are context |
| `hidden_check.py` | Being tried: a clear answer for suspension, frame, engine and electronics (`--check-hidden`) |
| `one_by_one.py` | Being tried: each photo in a request of its own, then all together (`--one-by-one`) |
| `split.py` | Being tried: visible and hidden damage as two separate questions (`--split`) |
| `possible.py` | Guesses about damage that no photo shows. Each needs a photo and a visible sign. A fired airbag always brings the seat belts |
| `second_look.py` | The finished list goes back with the photos, and wrong entries are crossed out. They stay in `assessment.json` and at the end of the readable report |
| `severity.py` | Light, moderate or heavy: only for sorting cars into the two halves. Not part of an assessment |
| `areas.py` | Groups parts into areas (front bumper, suspension), so a long list and a short one can be compared |
| `missing.py` | Asks once more what the photos show that the list lacks. Tried, off by default (`--add-missing`) |
| `big_warnings.py` | Two warnings, frame and wheels, from what the AI already wrote. No request of its own |
| `behind_wheel.py` | Being tried, not in the normal way: which parts usually break behind a hit wheel, counted from learning cars. No AI |
| `body_metal.py` | Being tried, not in the normal way: does the body need welding, the frame bench, or nothing? One request of its own, about $0.06 a car |
| `frame_signs.py` | Being tried, not in the normal way: is the body bent? 11 fixed questions (`data/frame_signs/questions.json`), photos only, one request of about $0.07 a car; code decides. `--score` compares with the real answers, `--questions` takes another list, such as `questions_2.json` (14 questions) `questions_3.json` (15), `questions_4.json` (16) or `questions_5.json` (16, the newest: torn or cracked metal added). A car folder may have photos only, without `listing.json`; `--truth` names another file with the real answers; `--collage` adds one picture with all photos side by side |
| `uk_letter.py` | Being tried, not in the normal way: one direct question, would a UK insurance inspector give this car S (skeleton damaged) or N, and why? Photos only, about $0.05 a car. `--score --truth <file>` compares with the real letters. `--run 2` and `--run 3` ask again, and the score takes the letter of most runs. `--version <name>` asks one of the other wordings in `direct_questions.json` |
| `door_gap.py` | Being tried, not in the normal way: one separate question, is the gap between front panel and front door uneven, left and right? Photos only, about $0.04 a car. `--score --truth <file>` puts it together with the saved answers of `uk_letter.py` |
| `skeleton_model.py` | First version trained on 24 Dec 2026, too weak for buying (results in `HANDOVER_training.md`): our own model for S (skeleton damaged) or N, on this Mac, without Gemini. `check` shows which cars it may learn from (free). `download` saves the photos of the learning cars, `numbers` turns photos into numbers with DINOv2 (or TIPSv2: `--model tipsv2`), `learn` trains the small last step and counts on cars it had not seen, `judge <folder>` gives one car a letter. `download`, `numbers` and `learn` need Copart's permission (signed 24 Dec 2026, test version only). The 46 locked cars are never read |
| `workshop.py` | At the top of the report: Frame Straightening Machine and welder, yes or no, with what for, where and why. Rules on what the AI already wrote, no request of its own |
| `score.py` | Found, missed, extra and disputed areas against `report.json`. Counts what the reader gets: no crossed-out parts, guesses included. Learning cars only |
| `pipeline.py` | One car, start to end. The blind test must run this same code |
| `report.py`, `assess.py` | The readable report and the terminal command |
| `model.py` | Gemini through Vertex AI or an API key |

**No photos, no assessment.** Damage is judged from the photos, so a car without them is refused.

Each damaged part is `seen` (in a photo), `likely` or `possible`. The readable report shows the `seen` ones and the guesses from
`possible.py`. The first `likely` and `possible` ones only help to make those guesses and stay in `assessment.json`.

## Known limits

- Measured on 5 learning cars only (22 Dec 2026, 7 Gemini models, one run each). Longer prompts about removed
  parts, airbags and high risk were tried once on Hydrogen, found nothing more and were taken out again
  (`data/prompt2_2026-12-22/`).
- The normal way was measured on 8 learning cars, one run, on Hydrogen only: of 102 parts named, 93 right and 9 wrong, but 24 of 73
  real parts missed (with the seat belt rule, added later to the saved answers). The rules of the second look were made with these same cars.
- Electrical faults and most hidden damage do not show in photos.
- `final_test_cars/` is refused without `--blind-test`. Use that once, for the final test.

## Damage report page

`uv run python -m damage_estimator.compare_page data/hand_check/new10-hydrogen-old.json` builds `data/damage_report.html`: for each car the photos, the real damage, and what the AI caught, missed and added. The comparison file is made by hand. Other comparisons: `possible-hydrogen.json` (`--out data/damage_report_two_lists.html`) and `inside-hydrogen.json` (`--out data/damage_report_short_list.html`, with guesses), `run2-second-look.json` (`--out data/damage_report_second_look.html`, the normal way).
