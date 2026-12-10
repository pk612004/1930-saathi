# 1930 Saathi

When the 1930 cyber-fraud helpline is busy, Saathi answers.

It is a voice agent that takes the call from a fraud victim, in Hindi, Hinglish, Punjabi, Tamil or English. It collects the numbers a complaint needs and reads them back to catch mistakes. Then it hands a ready case to a police officer while the money can still be frozen. Speech runs on Gnani AI (Prisma for speech-to-text, Timbre for the voice).

Student prototype. First built for Gnani AI's Great Indian AI Internship Challenge, and submitted to AI OpenBuild (Nov–Dec 2026). Not an official government service, and all data is synthetic.

- Demo video: https://youtu.be/6iRY0Z2dwTQ
- How it was built: [below](#how-this-was-built)

## The problem

- Speed decides recovery. 1930 operators have reported a 70–80% recovery rate when fraud is reported within two hours, and 15–20% after that (Times of India).
- The line is overloaded. 1930 handled about 3.24 crore calls in 2025, roughly one every second (The Mainstream).
- A complaint needs exact numbers, such as the UTR and the fraudster's UPI ID or account (Punjab Police). One wrong digit sends the freeze request to the wrong transaction.

## What it does

**On the call**
- Understands panicked, mixed-language speech on 8 kHz phone audio (Gnani Prisma), over a real phone line (Twilio, Exotel) or in the browser.
- Understands Indian ways of saying numbers: "saade teen hazaar", "dedh lakh", "chaar ek do…", "double five". Digits written in Devanagari, Gurmukhi and Tamil script are read too.
- Turns UPI IDs written in Indic script back into Latin letters. When a name can only be guessed from its sound, Saathi spells it back letter by letter and lets the caller spell it.
- Checks every number in code: "I heard 11 digits, a UTR has 12." The UTR and the fraudster's ID are read back one at a time, then the whole complaint is read back once more.
- If the scam is still going on (a "digital arrest" video call, or AnyDesk open), Saathi first tells the caller to cut the call.
- If the rules can't fill a field, an optional Evon LLM tries. Its answer is used only if it passes the same validators, and it can never add UTR digits the caller didn't say.

**For the officer**
- A queue ranked by money that can still be recovered, with a countdown ring on each case for the 2-hour window.
- A scam-type label on every case (KYC/bank, digital arrest, investment, job/task, sextortion, UPI/QR, other). Each label comes with a confidence and the words that triggered it. Unclear cases are marked "needs officer review", and the queue can be filtered by scam type.
- A live view of calls still in progress, filling in turn by turn.
- Mule-ring detection: complaints that paid the same UPI ID, mobile or account are linked. Two reports of the same UTR count as one victim, not two.
- A bank freeze-request draft, a portal-style complaint and an SMS to the caller, ready to send. Nothing is sent automatically.
- Officer login, an audit trail of every action, OTP check of the caller's number (it never blocks the complaint), rate limits and data retention.

## Run it

```bash
pip install -r requirements.txt
SAATHI_ADMIN_PASSWORD=choose-a-long-password python -m saathi.server     # http://127.0.0.1:8930
```

Without `GNANI_API_KEY` it runs in mock mode (browser voice, typed input). To host it, `render.yaml` sets up a free Render web service; enter `GNANI_API_KEY` and `SAATHI_ADMIN_PASSWORD` in the Render dashboard.

- `/caller.html`: pick a demo script and press Play script, or hold the mic and talk.
- `/console.html`: log in as `admin` and press **Load demo complaints**.
- `/verify.html`: the caller confirms the OTP from the SMS. In the demo, the code is in the console's SMS outbox.

Add officers with `python -m saathi.admin create-user NAME`. Delete old data with `python -m saathi.admin purge --days 30`.

Without a Gnani key it runs in mock mode: everything works, you type the caller's words, and a browser voice (labelled as such) does the speaking.

**Live Gnani:** copy `.env.example` to `.env`, add `GNANI_API_KEY`, then run `python scripts/check_gnani.py`.

**Phone calls:**
- Twilio: point the number's Voice webhook at `POST https://<host>/twilio/voice`.
- Exotel: add a Voicebot applet pointing to `wss://<host>/exotel/stream?key=<EXOTEL_STREAM_KEY>`.

**Evon (optional):** serve `gnani/gnani-evon-v3.3-30B-A3B` with vLLM and set `EVON_BASE_URL`.

## Testing

```bash
python -m pytest -q        # 157 passed, 3 expected failures (known classifier mistakes, kept as tests)
python -m eval.scam_eval   # scam-type classifier accuracy
python -m eval.run_eval --calls 500 --asr-error 0 0.25 --disfluency
python -m eval.blind2
```

| Check | Result |
|---|---|
| UTR correct, first heard → after validator and read-back (500 synthetic calls, 25% simulated recognition errors) | 72.7% → 99.3%; wrong UTR filed: 0% |
| Fraudster ID, first heard → final | 75.4% → 99.4% |
| Live-threat detection: recall / false positives | 96.2% / 0% |
| Blind phrasing set (48 items, all 5 languages), first run | 40/48 (83%) |
| Scam type, 28 labelled transcripts | 28/28 |
| Scam type, 14 held-out transcripts written after the classifier, run once | 6/14 (43%); all 8 misses were flagged "needs officer review" |

Limits, stated plainly:
- The synthetic calls come from this project's own generator, so they measure how well the dialog recovers from errors, not real-world accuracy.
- The scam-type classifier is made of keyword rules. It does well on common wording and badly on wording it hasn't seen. It also misses negation: "I did **not** share an OTP" still counts as an OTP scam. The known failures are listed in the disclosure doc.
- Still to verify with real people: Prisma on many real voices (`eval/run_real.py`), Timbre for Punjabi and Tamil, a live Twilio number, Exotel's message format, and native-speaker review of the Punjabi and Tamil prompts.

## How this was built

Speech-to-text and text-to-speech come from Gnani AI's Prisma and Timbre APIs. The optional LLM is Gnani's open-weight Evon. Phone audio comes through Twilio and Exotel. The problem statistics are cited inline above.

Parts of this repo were written with an AI coding assistant (Claude Code): the scam-type classifier with its tests and evaluation, the officer-console and caller-page redesign, a retry for Prisma 5xx errors, and this README. The voice intake, Gnani integration, dialog, validators, read-back, ring linking and the original 117 tests came before that. The classifier's known failure cases are in [eval/scam_samples.py](eval/scam_samples.py) (`KNOWN_FAILURES`); run `python -m eval.scam_eval` to see its accuracy.

## Layout

```
saathi/  numbers · translit · validators · extract · classifier · dialog · prompts · priority · clusters · outputs
         db · security · sms · telephony · server · admin · demo
         providers/  gnani (Prisma, Timbre) · llm (Evon) · ws
web/     caller · console · login · verify · collect · overview
eval/    scenarios · run_eval · stress · blind · blind2 · scam_samples · scam_eval · run_real
tests/   157 tests, including a fake Gnani API and a simulated Twilio/Exotel stream
```

## Safety

- Synthetic data only. Volunteers read invented cards, and only after giving consent.
- Every draft is for an officer to review. Nothing is sent to a bank or a government system.
- The AI never rejects a complaint, and every officer action is logged.
