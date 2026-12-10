# AI-assisted change: scam-type classifier

**Disclosure for the hackathon.** This feature was written by an AI coding assistant (Claude Opus 5.5, in Claude Code), working from the project owner's request. The owner reviews the change and decides whether to keep it. Date: 10 Dec 2026.

## What was asked

From the call transcript, find the scam type: KYC/bank impersonation, digital arrest, investment/trading, job/task, sextortion, UPI/QR, or other. Save the type, a confidence and a one-line reason on every case. When the confidence is low, mark the case "needs officer review". In the officer console, show a badge for the type on every case and add a filter by scam type. Don't break the existing tests. Write tests with labelled transcripts, print the accuracy, and write down where the classifier fails.

## What was built

**`saathi/classifier.py`**, a keyword classifier made of rules. There is no model.

- Each of the 6 types has cue phrases with a weight. 3 means strong: the phrase is almost only said in that scam. 2 means medium. 1 means weak: the phrase is common to several scams. The cues are written in Hinglish, English and Devanagari, with a few in Gurmukhi and Tamil script. A type's score is the sum of the weights of its distinct cues found in the transcript. A short cue inside a longer one already found (`qr` inside `qr code`) adds nothing.
- `confidence = min(0.95, min(1, top/5) × top/(top + second))`. The first part asks whether there is enough evidence, the second whether one type clearly wins.
- `needs_review` is true when confidence is below 0.6 or the type is `other`.
- The reason is one line, for example *"Caller said 'cbi', 'parcel', 'drugs'; also some Sextortion cues ('video call')."*
- The input is only what the caller said (all caller turns). Saathi's own questions are left out.
- Cues are deliberately left out where they would fire on ordinary answers to the number questions, such as "double five", payment app names and bank names. A test checks this.

**Where the result is stored.** `Case` has five new fields: `scam_type`, `scam_label`, `scam_confidence`, `scam_reason` and `scam_needs_review`. They are saved in the case JSON in SQLite. The dialog reclassifies after every caller turn, so a live call also has a type. Cases saved before this change are classified when the store loads them, and saved again.

**The existing `fraud_type` is unchanged.** `extract.classify_fraud` still drives the dialog (threat check, payment-mode inference) and the portal sub-category. The new classifier sits beside it and gives the officer a coarser type with a confidence. Both labels appear on a queue card (see Limitations).

**Officer console**
- Every queue card has a scam-type badge: a coloured dot and the confidence %. A yellow **Needs officer review** badge appears when the case is flagged.
- A **Scam type** dropdown above the queue lists every type with its count, plus a "Needs officer review" option.
- The case detail has a "Scam type" row with the badge, the confidence and the reason.
- API: `GET /api/queue?scam_type=<type>` filters on the server. The console itself filters in the browser.

## Files

| File | Change |
|---|---|
| `saathi/classifier.py` | **new**, the classifier |
| `eval/scam_samples.py` | **new**: 28 labelled transcripts (4 per type), a 14-item held-out set, 3 known failure cases |
| `eval/scam_eval.py` | **new**: `python -m eval.scam_eval` prints accuracy per type, the held-out score and the failure cases |
| `tests/test_classifier.py` | **new**: 43 tests (40 must pass, 3 are expected failures) |
| `saathi/models.py` | 5 new `Case` fields |
| `saathi/dialog.py` | classifies after each caller turn (2 lines) |
| `saathi/store.py` | scam fields in queue rows, a `scam_type` filter, backfill of old saved cases |
| `saathi/server.py` | `?scam_type=` on `/api/queue` |
| `web/console.html`, `web/js/console.js`, `web/css/app.css` | badge, review badge, filter dropdown, detail row |
| `docs/AI_OPENBUILD_CHANGES.md` | this file |

## Test results

```
python -m pytest -q
157 passed, 3 xfailed
```

- **All 117 existing tests still pass.** The 40 new tests pass. The 3 `xfailed` are the documented failure cases below. They are marked `strict`, so if one ever starts passing, the suite tells you.
- Accuracy is printed by `test_accuracy_report` and by `python -m eval.scam_eval`:

| Set | Result | How much to trust it |
|---|---|---|
| Labelled samples (28: 4 per type; Hinglish, English, Devanagari) | **28/28 = 100%** | **Low.** The samples were written before the cue lists, but by the same author, who then wrote cues for that kind of wording. This is a regression check, not a real accuracy. |
| **Held-out set** (14 items; written after the classifier existed; run once; not tuned on) | **6/14 = 42.9%** | **The more honest number.** Two of the six correct answers are `other` cases. Of the 12 real scam types, only **4** were classified correctly. |
| Wrong held-out answers flagged "needs officer review" | **8/8** | Every miss had confidence ≤ 0.2, so in this set the review flag caught all the mistakes. |

**What this means:** the classifier is reliable when the caller uses the usual words ("KYC", "CBI", "parcel", "QR code", "registration fee"). It does not understand new wording. In this set, though, it knew when it didn't understand. Real call transcripts have not been tested.

## Failure cases

Three phrasings it gets wrong, all kept as `xfail` tests. The dangerous ones are those where the classifier is wrong **and still confident**, because then the review flag does not help.

| # | Caller said | Should be | Got | Why |
|---|---|---|---|---|
| 1 | "Telegram pe task diya, pehle chhota invest karo phir bada profit milega bola, trading jaisa dikhta tha" | Job/task | Investment/trading, **0.67, not flagged** | Task scams sell the deposit as an "investment" with "profit". The investment cues outweigh one "task". These two scams really do overlap. |
| 2 | "maine koi KYC nahi karwaya, na koi OTP diya, phir bhi paise kat gaye" | Other | KYC/bank, **0.95, not flagged** | **Negation is not understood.** "KYC" and "OTP diya" are matched even though the caller denies them. This is the worst failure: wrong and fully confident. |
| 3 | "video call pe police wala bana aur bola tumhari video hamare paas hai, case band karne ke paise do" | Sextortion | Digital arrest, **0.64, not flagged** | Sextortion follow-ups often pretend to be police. "police" + "video call" + "case" look like digital arrest. |

Held-out misses (all flagged for review), grouped by cause:
- **Vocabulary not in the cue lists:** "forex", "guaranteed income", "visa aur kaam", "intimate pictures", "national secret investigation", "PIN dalte" (the cue list has "pin dala" and "pin daal", but not this verb form).
- **Romanised Tamil:** "panam pottu, labam varum" (investment). There are almost no Tamil or Punjabi cues in Latin script.
- **A weak cue decides the type:** "Instagram" counts as a weak sextortion cue, so an Instagram forex ad became sextortion at 0.2. "link bheja" makes a marketplace UPI scam look like KYC.

## Limitations and next steps

- Rules only. A natural next step is to call Evon (already wired in `providers/llm.py`) when `needs_review` is true and show its answer as a second opinion. Evon's output should not overwrite the rule result without checks.
- Negation handling, e.g. ignoring a cue when "nahi"/"na"/"not" comes right before it, would fix failure case 2.
- Queue cards show both the older portal-oriented `fraud_label` (8 types) and the new badge (7 types). They can disagree. For example, the demo homemaker case is "Remote-access app takeover" in the old label and "KYC / bank impersonation" in the new one. Both are defensible, but an officer may find it confusing. Merging the two taxonomies is a product decision for the owner.
- There is no officer "override type" button yet. The console says the type comes from keyword rules.
- The screenshots in `docs/screens/` and the "117 tests" in the README were not updated.

## Follow-up: console redesign

The owner asked for a flashier console. A dark "command-center" theme was built first. The owner then shared their own slide screenshots as a style reference, and the console was **restyled to match them**. The dark theme was removed. This work was also done by the AI assistant.

- **Theme (`web/css/console-theme.css`, new).** It is loaded only by `console.html` (`<body class="cc">`); the other pages keep `app.css`. The look:
  - light sky-blue background with flat cloud and network-line decoration
  - deep-navy text in the rounded geometric **Outfit** font, loaded from Google Fonts with a system-font fallback
  - a cyan→violet→pink strip along the top
  - section titles as blue pill tags
  - pill-shaped badges and tabs
  - rounded white cards with soft shadows
  - pink to mark the selected case and the active chart bar
  - a navy "reality check" style card, with yellow highlights, for the hero number and the live-threat callout
- **Mascot.** An original flat SVG robot named "Saathi" sits in the hero card, wearing a headset and with "1930" on its chest. It is drawn in the style of the reference slides. No logos from the reference slides were used.
- **KPI cards with line icons.** Money still recoverable (hero), in window, freeze requested, past the window, **live threats** (new), **needs review** (new) and next to run out.
- **"By scam type" chart.** Pill bars with a Cases / ₹ lost toggle and a hover tooltip. Clicking a bar filters the queue, in step with the dropdown. The selected bar turns pink and the rest turn grey, as in the reference. Calls still in progress are not counted, and ₹ lost leaves out duplicate reports.
- **"Where the money stands."** A segmented bar (at risk / freeze requested / past the window) with a legend and ₹ values.
- **Queue cards.** A coloured left edge shows urgency: green = time left, orange = under 30 min, grey = window passed.
- **Colours.**
  - The scam-type dot hues are a categorical palette. A colour-blindness and contrast validator passes them on the white surface. Four hues are below 3:1 contrast, so every dot sits next to its text label.
  - The chart bars use a single blue, plus pink for the selected bar. The money bar uses status colours, and each segment carries a label and a value.
- **Decluttered after owner feedback ("too much text").** The changes:
  - five header status badges became two pills ("Gnani AI live", "synthetic data"), with the details shown on hover; the disclaimer line moved into the hover text of the "synthetic data" pill
  - the KPI cards went from 7 to 5; freeze-requested and past-window totals now appear only in the money chart
  - KPI subtitles were removed
  - queue cards no longer show the older `fraud_label`, which could disagree with the new scam badge
  - confidence and the priority breakdown moved into hover text
  - the case title now shows the new scam type
  - the SMS outbox and caller feedback panels start folded
- **Shapes changed after owner feedback** ("the boxes look AI-generated"). Rectangles were replaced with circles, ovals and capsules, and most of the rings carry data:
  - KPI numbers sit in round bubbles. In the "Next to run out" bubble, a ring shows how much of that case's window is left.
  - The hero is a capsule, with the mascot in a circle.
  - Queue cards are capsules with a countdown ring: minutes left, with the ring showing the share of the 2-hour window still open.
  - The "Golden window left" clock is a big circle with the same ring.
  - "Where the money stands" became a donut chart with the total in the centre.
  - The live-threat alert is a capsule, and the summary is a speech bubble.
  - The mule-ring graph sits on an oval.
  - The large panel boxes behind the case detail and the right column were removed.
- **Files changed:** `web/console.html`, `web/js/console.js`, and `web/css/console-theme.css` (new). Python was not changed. The tests still pass: 157 passed, 3 xfailed.

## Follow-up: README and video script

- **`README.md`** was rewritten by the AI assistant in plainer language for AI OpenBuild. It also gained:
  - the scam-type classifier and the new console
  - the scam-type test results (including the 43% held-out score)
  - the known limits
  - a "How this was built" section that credits Gnani, Twilio and Exotel and links this file
- **`docs/VIDEO_SHOT_LIST.md`** was rewritten for the new console and the classifier, by the AI assistant. The admin password that was written in the old version was removed; the presenter now picks one before recording. The old password is still in earlier commits. It only works for a server running on the presenter's own laptop, and should not be reused anywhere.

## Follow-up: caller page and Prisma retry

- **Caller simulator restyled** to match the console (new `web/css/caller-theme.css`, loaded with `console-theme.css`; `web/caller.html` and `web/js/caller.js` changed). It now has a rounded phone frame with a navy call header and robot avatar, rounded chat bubbles, a round gradient mic that pulses while recording, the golden window as a countdown ring, a pill-shaped timeline with round markers, and pill demo-script chips. Only the look changed: the call flow and the API are the same.
- **Prisma 5xx retry:** during a live test Gnani's STT returned a Cloudflare 504. `saathi/providers/gnani.py` now retries a 5xx once after one second. If it still fails, the caller page shows a short "speech service is busy, please say that again" message instead of the raw error.
- Tests after both changes: 157 passed, 3 xfailed (unchanged).

## Environment notes

- `pytest` was not installed on this machine and was installed so the tests could run. `playwright` was also installed, only to screenshot the console in headless Chrome during the redesign. That check ran against an in-memory store with mock voice and LLM, not against `data/saathi.db`. Neither package was added to the project.
- `.env` was never opened, read or printed by the assistant. (The app's own `saathi/config.py` loads `.env` into the environment when tests import it. That is existing project behaviour, and nothing from it was displayed.)
