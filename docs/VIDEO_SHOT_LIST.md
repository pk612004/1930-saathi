# 1930 Saathi: demo video shot list (AI OpenBuild)

The video is about 2 minutes after editing. You speak in simple English. When Saathi (the Gnani voice) speaks, stay quiet.
There are 5 clips; record each one separately, and if you make a mistake, redo only that clip.

## A. Before recording (about 10 minutes, not on camera)

1. **Stop any server that is already running** on port 8930 (for example one started by Claude Code).
2. **Start from a clean demo database, keeping a backup** (PowerShell, in the project folder):
   ```powershell
   New-Item -ItemType Directory -Force data\backup | Out-Null
   Move-Item data\saathi.db* data\backup\ -Force
   $env:SAATHI_ADMIN_PASSWORD = "<choose a password, 10+ characters>"
   python -m saathi.server
   ```
   - The output should include `STT: gnani-prisma  TTS: gnani-timbre  mock=False`.
   - Log in as `admin` with the password you just chose. Never show it, or the `.env` file, on camera.
3. **Clean up the browser:**
   - Close every other tab.
   - Hide the bookmarks bar (Ctrl+Shift+B).
   - Turn on Windows **Do not disturb**.
4. **Open two browser windows:**
   - **Window 1:** `127.0.0.1:8930`, the Overview page. You will also use it for the Caller page.
   - **Window 2:** `127.0.0.1:8930/console.html`.
     - Log in, then click **Load demo complaints**.
     - Check that the navy capsule at the top shows about **₹4,23,500**, and that the round bubbles show **Live threats 2**.
     - Press **Ctrl + Shift + R** once, so the new design loads.
5. **Set up the Caller page (Window 1):**
   - Tick "Play agent voice" ✅ and set Language to Auto-detect.
   - Set the volume to about 60%. **No earphones.**
6. **Set up the recorder:**
   - Press **Win + Shift + R** (Snipping Tool) and select the full screen.
   - Turn **Mic ON** and **System audio ON**.
   - Do a 5-second test and play it back. You should hear yourself and the Saathi voice.

---

## Clip 1: The problem (Window 1, Overview) ~15 s

| Do | Say |
|---|---|
| Window 1 full screen on **Overview**. Start recording | "Hi, I'm Prakash. When someone in India loses money to online fraud, they call the 1930 helpline." |
| Scroll slowly to **Why it matters** | "If it's reported in the first two hours, most of the money can often be stopped. After that, very little. But the line is often busy." |
| Scroll back up | "So I built 1930 Saathi: a voice agent that answers when 1930 is busy, built on Gnani's Prisma speech-to-text and Timbre voice." |

## Clip 2: Saving the caller first (Window 1, Caller, mic) ~20 s

| Do | Say |
|---|---|
| Click **Caller**. Start recording | "Let me be the victim." |
| Click **Start call** and wait for the greeting to finish | (quiet) |
| **Hold** the mic button and say: *"CBI wale video call pe hain, abhi bhi call chal raha hai"*, then **release** | (you are acting as the caller) |
| Saathi speaks the safety warning | (quiet until it ends) |
| Point at **Live threat** on the right | "Prisma understood my Hinglish. The scam is still going on, so Saathi first tells me to cut that call." |
| Click **End call** | |

## Clip 3: Every number checked, live on the officer's screen (split screen) ~30 s after speed-up

| Do | Say |
|---|---|
| Caller window left (**Win + ←**), Console window right (**Win + →**). If the text is cut off, press **Ctrl + −** once in each | |
| In the Caller window, pick **"KYC call, UTR said with a missing digit (validator demo)"**. Start recording | "A second caller. On the right is the officer's console." |
| Click **Play script**. The **On call now** card fills in on the console | "The officer watches the case being built while the caller is still talking." |
| When Saathi says it heard 11 digits | "The caller missed a digit of the transaction number. Saathi noticed and asked again." |
| When Saathi reads the numbers back | "Every number is read back and confirmed before it is saved." |
| The call ends. A capsule with a **KYC / bank** badge appears in the queue, and the toast says **RING-01 now has 4 victims** | "It's the fourth victim who paid the same UPI ID, so the console raises a mule-ring alert." |

In editing, speed the waiting part up 2×.

## Clip 4: The scam-type classifier (Window 2 full screen) ~25 s

| Do | Say |
|---|---|
| Window 2 full screen (**Win + ↑**). Start recording. Point at **By scam type** on the right | "Each call is also classified by scam type: KYC, digital arrest, investment, job, sextortion or UPI QR." |
| Click the **KYC / bank** bar. The bar turns pink and the queue filters | "One click and the officer sees only KYC scams." |
| Open a KYC case. Point at the **Scam type** row (badge, 95%, *Caller said 'kyc'…*) | "Every type comes with a confidence and the exact words that triggered it, so the officer can check it." |
| Click the bar again to clear the filter. In the dropdown, pick **Needs officer review** | "When it isn't sure, it says so. On phrasings it hadn't seen, it was right only 43 percent of the time, but every wrong answer was flagged for review." |

## Clip 5: What the officer does (Window 2) ~25 s

| Do | Say |
|---|---|
| Point at the navy capsule with the robot | "At the top: how much money can still be saved inside the golden window." |
| Point at the **Next to run out** bubble and its ring | "This ring shows how much time the next case has left." |
| Click a case in the queue. Point at the big round **Golden window left** clock | "Every case has its own countdown and timeline." |
| Click **Mark freeze request sent**. Point at the donut **Where the money stands** | "When the freeze request goes out, that money moves from 'at risk' to 'freeze requested'." |
| Click the **Bank freeze request** tab | "The bank letter and the SMS to the victim are already drafted." |
| (end) | "In synthetic test calls, no wrong transaction number was filed. 1930 Saathi: built on Gnani AI, with parts written using Claude Code, as disclosed in the repo. Thank you." |

---

## B. Editing (Clipchamp, comes with Windows)

1. **Clipchamp** → **Create a new video** → drag in clips 1 to 5, in order.
2. Trim the silent start and end of each clip.
3. In clip 3, split out the waiting part and set it to **Speed 2×**.
4. Optional: add a last frame with the GitHub link.
5. **Export → 1080p**. Watch it once with sound.

## C. Putting it on Devpost

1. Upload to **YouTube** with visibility set to **Unlisted**. Unlisted works with a link, but the video does not show in search.
2. Copy the link and paste it into the **video** field of the Devpost submission form.
3. Play the video once in a private/incognito window, to check that it opens for people who are not logged in.

Target length: about 2 minutes.
