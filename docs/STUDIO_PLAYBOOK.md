# STUDIO PLAYBOOK — publishing many MIT-licensed games on Play

Saved 2026-12-07 from the owner's brief, for every future session. Scope: we publish
multiple open-source games, not just one or two.

**Studio hub (where Hanami Drift and the other ported games live, and future games
land): https://github.com/Rishidev-20thcenturey/awesome-opus-5.5-games**
**Second candidate game: Turbo Kart Rally (MIT, already built) — decided after Hanami
Drift is live.**

## LICENCE CHECK (per game)

- Code licence must be MIT/BSD/Apache (GPL only if we publish our source too).
- Check assets, music, fonts, models separately; no CC-BY-NC for paid/ads use.
- OFL fonts are fine; CC-BY needs credit.
- Record the upstream commit SHA + copy its LICENSE. Save the exact commit we used
  (like 4c2da60c for Hanami Drift) — the MIT rights for that version are permanent
  even if the author re-licences later.
- Add an in-app Credits/Licences screen with the original copyright, e.g.
  "Based on Sakura Rally © 2026 Summer Engine, MIT Licence" plus the licence text.
- Never use the original name or logo; rename and rebrand.
- "Public on GitHub" ≠ free to use: no LICENSE file = all rights reserved.
- Apache 2.0: fine, needs a NOTICE file. MIT: keep copyright + licence text.
- Nice extra: email or tag the original developer when a game goes on Play —
  goodwill and it tells them their credits screen exists.

## PLAY SAFETY

- Google rejects/suspends apps that are copies or reskins with little added value
  ("repetitive content" / spam policy). Repeated rejections can ban the whole
  developer account, and linked accounts too.
- Every game must add real value: touch controls, optimisation, new modes, new
  branding. Hanami Drift is the model (touch layer, phone optimisation, race mode,
  new name/branding, store assets). A plain re-upload is risky.
- Check the game isn't already on Play (by the author or someone else).
- Launch roughly 1 game every 1–2 months, quality over quantity.
- One developer account only. Never make extra accounts to dodge rules.
- Later, with several games: an organisation account (needs a registered business +
  a D-U-N-S number) skips the 12-tester rule and looks more professional.

## PIPELINE

Find (licence scan) → Fetch upstream at a pinned commit → Patch (mobile layer, perf,
rename, branding — prepare.py style) → Build (APK + signed AAB) → Store assets
(screenshots, video, reel — videos go to Releases, never git) → Closed test
(shared tester group, 12+ for 14 days) → Production.

- CI builds APK + AAB, with its own upload key per game (GitHub secrets + offline
  backup). Play App Signing for every app.
- One GitHub Pages site with a privacy policy page per game.
- One Google Group of testers, reused for every game's closed test.

## PER-GAME CHECKLIST

- Package `com.rishidev.<game>`
- Icon 512×512 · feature graphic 1024×500 · screenshots · short video · descriptions
- Privacy policy page (one GitHub Pages site, page per game)
- Data safety form · content rating · target audience 13+
- Pricing decided **before publishing** — a free app can never become paid later.
  (Paid → free is possible but can't be undone.)
- Closed test: 12+ testers for 14 days; as far as we know this applies to each new
  app on a personal account — check the Play Console.

## PER-GAME FLOW (once per account, then reusable)

Once for the account:

- Developer account ($25), identity verification.
- Payments profile: PAN, W-8BEN (15% withholding), opt in to the 15% fee.
- Pick a studio name as the developer name (e.g. "Rishidev Games") — all games appear
  under it, so it looks like a real studio.
- One privacy-policy website on GitHub Pages (page per game).
- One Google Group of testers (12+, reused across games).

For every game:

1. Licence check (above) — code + assets + credits screen.
2. Rename, new icon and branding, package `com.rishidev.<game>`.
3. Mobile layer and improvements (the value-add).
4. CI builds APK + AAB, own upload key (backed up offline + in GitHub secrets).
5. Store assets: icon 512, feature graphic 1024×500, screenshots, short video,
   descriptions.
6. Forms: privacy policy, Data safety, content rating, target audience 13+.
7. Closed test: 12+ testers for 14 days (check Play Console for current rules).
8. Production review (up to 7 days), then launch — post the reel.

## ORDER

1. **Hanami Drift launch** (AAB first)
2. **Winter update**
3. **Next game** — Turbo Kart Rally candidate (MIT, already built)

## NOTES

- The main hub — where Hanami Drift and the other games were ported from, and where
  future games will be tracked:
  <https://github.com/Rishidev-20thcenturey/awesome-opus-5.5-games>
- Videos always go to GitHub Releases, never into git.
- No FPS meter in releases. Free tools only. Don't change race tuning/performance.
