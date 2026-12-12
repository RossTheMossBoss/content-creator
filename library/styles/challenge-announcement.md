---
style: challenge-announcement
updated: 2026-12-09
formats: ["9:16"]
target_length_s: [30, 60]
target_avg_shot_s: [0.7, 1.6]
target_first_motion_s: [0, 0.5]
target_last_shot_s: [0.3, 3]
---
# Style: challenge-announcement

**What it is:** a creator-led, real-footage vertical video that announces or shows a real-life game (manhunt,
hide and seek, "last to be found"): a host talks straight to camera, the rules land as big words and inserts,
tension builds with a countdown, and the place, date or prize is revealed at the end.
**Use when:** "challenge video", "MrBeast-style", "manhunt / hide and seek video", "Hunger Games style invite",
a game or event invitation starring the user, a recap of a game day.
**Built with:** cut.py on the user's own footage (no animation look) + adkit captions + SoundCraft tension music
(heartbeat, sub hits, risers, ticking) + screen recordings of the game app.

## Structure (seconds, for a 45-55 s invite)
1. **Hook (0-3 s):** either a 0.3-0.5 s burst of the most intense shots (running, hand on shoulder, map ping),
   then cut to the host, or the host's first line already moving at 0 s. Something moves by 0.5 s.
2. **Announcement (3-12 s):** locked-off host, direct address, jump cuts every 1-2 s inside the same framing.
3. **Rules (12-35 s):** one rule = one line + one insert (app map, timer, hand on shoulder, running feet).
   Each rule gets its own big keyword on screen. Cuts 0.7-1.2 s.
4. **Tension (35-45 s):** countdown HUD, heartbeat, cuts accelerate to 0.3 s.
5. **Reveal (45-52 s):** wide of the place, then date in huge type; hold 2-3 s after a silence beat.
6. **End card (last 2-4 s):** title, date, place, call to action (install the app, confirm by...).

## Rhythm
- Talking sections: 1-2 s per jump cut. Montage/inserts: 0.6-1 s. Climax bursts: 0.3 s.
- The intro talk can run 5-6 s in one framing with jump cuts (MrBeast hidden people: 6.3 s before the first framing change).
- Cut on the word or on the beat; reveal on a downbeat after a short silence.

## Look and sound
- Real light, no heavy grade; slightly crushed blacks and grain for night/forest ("Hunger Games" tone).
- Optional cinematic mode: 16:9 letterbox inside 9:16 with a permanent title in the top bar (Mack Hopkins).
- Captions: one word at a time, bold condensed, white with black stroke, centre of frame; keywords in a colour
  (money green; hunters red, runners green; or yellow emphasis).
- Countdown timer as a big HUD (top centre or giant centre numerals) ticking every second.
- Player HUD: row of face icons at the top, crossed out when caught (Matt Larose).
- Sound: tension bed (low drone + heartbeat), sub hit on each rule word, riser into the reveal, clock ticks during
  countdowns, silence right before the reveal. Original music only.

## Techniques (each mapped to a tool)
| Technique | Why it works | How (kit call / recipe) | From reference |
|---|---|---|---|
| Preview burst hook | Shows the payoff before the explanation | cut.py: 4-6 clips of 0.3-0.5 s at the start, flash transitions | Braeden Days |
| One-word captions with colour-coded keywords | Readable muted, team colours teach the rules | adkit word-by-word captions, accent colour per team word | ManhuntApp, MrBeast x2 |
| Big countdown HUD | Turns waiting into tension | EffectCraft text layer driven by time, tick sfx per second | MrBeast hidden people, Matt Larose |
| Player face HUD | Introduces the cast, shows who is out | photos in circles at the top, red X on "caught" | Matt Larose |
| App screen insert | Proves the mechanic (ping on a map) | screen recording, EK.push 1.0 -> 1.15 | ManhuntApp |
| Rule cards over the host | Rules readable at a glance | adkit card/sticker over the locked-off shot | Braeden Days |
| Letterbox + fixed title | Movie trailer feel | 1080x1920 comp, 16:9 footage centred, title text in the top bar | Mack Hopkins |
| Accelerating cuts into the reveal | Builds tension | clip durations 1.0 -> 0.6 -> 0.3 s before the reveal | all |

## Lessons learned
- Don't cut a physical exit: let the host leave the frame, then cut to a still beat (about 0.7 s) before they speak.
- Keep the intro lines that build the joke, and the host's whole explanation of the rules.
- Introduce players like a ceremony: one portrait each, a number, a slow push, a deep hit per name.
- For a birthday or event invite, keep it a challenge video, not a party-card template.
- Trailers need suspense: black held beats, a heartbeat that speeds up, a fast montage, total silence, then the title.
- If the host signs off straight into a post-credits scene, don't put the end card in the middle. It goes last.
- If the speaker mixes languages, detect the language of each sentence before captioning. A forced language silently
  translates.
- Stock footage: check the licence of each clip, and grade it all to one look.

## References
- [2026-12-09_mrbeast-spot-hidden-people](../references/2026-12-09_mrbeast-spot-hidden-people.md): countdown HUD, one-word captions, 0.7 s median shots
- [2026-12-09_mrbeast-buy-feastables](../references/2026-12-09_mrbeast-buy-feastables.md): walk-and-talk, keyword boxes, money in green
- [2026-12-09_manhuntapp-this-is-peak](../references/2026-12-09_manhuntapp-this-is-peak.md): night manhunt, app ping insert, team colours
- [2026-12-09_braeden-days-catch-me](../references/2026-12-09_braeden-days-catch-me.md): masked host announcement, preview burst hook, rule cards
- [2026-12-09_mack-hopkins-hunted-100](../references/2026-12-09_mack-hopkins-hunted-100.md): letterbox cinematic, permanent title, flash bursts
- [2026-12-09_matt-larose-parkour-hide-seek](../references/2026-12-09_matt-larose-parkour-hide-seek.md): 10 s locked-off rounds, giant countdown, face HUD
- [2026-12-10_hidetag-manhunt-irl-friends](../references/2026-12-10_hidetag-manhunt-irl-friends.md): phones-circle hook, one-sentence rule captions, closing question
- [2026-12-10_bounty-manhunt-50000](../references/2026-12-10_bounty-manhunt-50000.md): prize as one image, app room screen; too long (144 s)
- [2026-12-09_kelvix-6-vs-2-hunters](../references/2026-12-09_kelvix-6-vs-2-hunters.md): counter-example, 148 s is too long
- [2026-12-09_tareq-hunger-games-irl](../references/2026-12-09_tareq-hunger-games-irl.md): one 6 s selfie take, start circle as the image
