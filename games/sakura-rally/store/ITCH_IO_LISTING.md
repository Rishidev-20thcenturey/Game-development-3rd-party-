# Hanami Drift — itch.io Setup & Listing Copy

Everything below is ready to copy-paste on your phone in ~10 minutes.

---

## Step 1 — Create Account & Enable "Payouts by itch.io" (No Card Needed Today)

1. Go to **https://itch.io/register**
   - Pick your username (this becomes your studio URL: `https://<username>.itch.io/hanami-drift`).
   - Check **"I'm interested in distributing content on itch.io"**.
2. Go to **https://itch.io/user/settings/payment** (Creator Settings → Payment / Seller):
   - Choose **"Collected by itch.io, paid out later (Payouts)"**.
   - *(With this mode, itch.io collects buyer payments for you and holds your balance safely — you do NOT need to connect a debit card, Stripe, or PayPal today. You only connect PayPal/Payoneer + PAN later when you want to withdraw money.)*
   - Under **Revenue sharing**, you can set itch.io's open revenue share to **`10%`** (default) or **`0%`–`5%`**.

---

## Step 2 — Create the Game Page (`https://itch.io/game/new`)

### Top Fields
- **Title:**
  ```text
  Hanami Drift
  ```
- **Project URL:**
  ```text
  hanami-drift
  ```
- **Short description or tagline** *(max 120 chars)*:
  ```text
  A stylized rally through Japan's mountain roads — race six rivals, drift every hairpin, spring to autumn.
  ```
- **Cover Image (`630×500`):**
  Upload `games/sakura-rally/store/deliverables/itch_cover_630x500.png`
- **Gameplay Video / Trailer URL:**
  *(Optional — once you upload your 20s preview or 27.7s status video to YouTube, paste the YouTube link here)*
- **Classification:** `Games`
- **Kind of project:** `Downloadable`
- **Release status:** `Released`

### Pricing
- Select **"$0 or donate"** OR **"Paid"**:
  - **Recommended for paid launch:** Select **Paid** → Minimum price **`$1.99`** (Suggested price **`$2.99`**).

### Uploads
1. Download your signed APK from your GitHub Release:
   - https://github.com/Rishidev-20thcenturey/Game-development-3rd-party-/releases/download/hanami-drift-v1.0.0/HanamiDrift-v1.0.0.apk
2. Tap **"Upload files"** on itch.io, select `HanamiDrift-v1.0.0.apk`, and check the **Android** checkbox (`[x] Android`).

---

## Step 3 — Details / Full Description (Copy & Paste)

```markdown
**Hanami Drift (桜 — 花見)** is a cel-shaded arcade rally game set on Japan's winding mountain passes. Carve through cherry-blossom hairpins on **Hanami Pass** and golden-hour maple valleys in **Momiji Valley**.

### Game Modes
* **Race Mode:** Standing start against six AI rivals across two full laps — clean lines and committed drifts win corners.
* **Time Attack:** Chase bronze, silver, and gold medals against the clock on every stage.
* **Free Roam:** Drive the entire connected mountain network from spring to autumn at your own pace.

### Features
* **Two Seasonal Stages:** *Hanami Pass* (spring cherry blossoms, tarmac hairpins, gravel esses) and *Momiji Valley* (autumn golden hour, stone bridges, service park).
* **Tuned Mobile Touch Controls:** Responsive left/right steering, throttle, brake, and handbrake drift built for phones, plus haptic road feedback.
* **Offline & Private:** No ads, no microtransactions, no internet connection required.

### System Requirements (Android)
* **OS:** Android 7.0+ (64-bit `arm64-v8a`)
* **Storage:** ~80 MB
* **Permissions:** Vibration only (haptics)

---
*Built with Godot Engine 4.7. Adapted from Sakura Rally by Summer Engine (MIT License, © 2026 Summer Engine).*
```

---

## Step 4 — Genre, Tags & Screenshots

- **Genre:** `Racing`
- **Tags** *(enter up to 10)*:
  `racing`, `drifting`, `rally`, `arcade`, `stylized`, `low-poly`, `japan`, `anime`, `godot`, `singleplayer`
- **Screenshots (upload on the right sidebar):**
  Upload the 5 screenshots from `games/sakura-rally/store/deliverables/screenshots/`:
  1. `01_hanami_drift.png`
  2. `02_race_six_rivals.png`
  3. `03_drift_every_corner.png`
  4. `04_spring_to_autumn.png`
  5. `05_beat_the_clock.png`

---

## Step 5 — Visibility & Access

- At the bottom of the page, set **Visibility & access** to **Public** and click **Save & View Page**.
