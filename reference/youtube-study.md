# Learning from YouTube: scout, listen, study a channel

[analyze-online.md](analyze-online.md) **watches** a video (contact sheets, cut timing). This file adds three
things it can't do:

- **A. Scout**: find what is working in a niche right now (the last 30 days).
- **B. Listen**: read what is said, through the full transcript with timestamps.
- **C. Study a channel**: pull one creator's repeatable formula from their top videos, and the techniques a
  tutorial channel teaches.

All of it runs in the **built-in browser** with the JavaScript tool, with no downloads and no extra installs.
Tested 2026-12-11.

When to use it:
- the user wants videos like a creator's;
- the user wants to know what's working in their niche now;
- the user sends a talking video (host to camera, UGC, tutorial), where the words carry it;
- before making a new style card, when there are no references yet.

## 0. First visit on a fresh profile
- YouTube shows a cookie wall ("Before you continue"). Click **Reject all** (`find` "Reject all", then click it).
  Until then, buttons have zero size and the transcript never loads.
- Pause videos before leaving a page: `document.querySelectorAll('video').forEach(v => v.pause())`.

## A. Scout a niche (last 30 days)

Open a search filtered to this month: `https://www.youtube.com/results?search_query=<words>&sp=CAMSAggE`.
- `sp=CAMSAggE` is the filter for "this month, by view count". YouTube does not sort strictly, so sort the
  results yourself with the snippet.
- Use 2-4 searches with the words a viewer would type (e.g. `bakery reel`, `coffee shop ad`,
  `sourdough recipe short`). Add `shorts` to lean towards vertical videos.

YouTube serves two result layouts: old (`ytd-video-renderer`) and new (`yt-lockup-view-model`). This snippet
reads both and skips ads.

```js
await new Promise(r => setTimeout(r, 2500));
const num = s => { const m = /([\d.,]+)\s*([kKmMbB]?)/.exec(s || ''); if (!m) return 0; const n = parseFloat(m[1].replace(',', '.')); return Math.round(n * ({ k: 1e3, m: 1e6, b: 1e9 }[m[2].toLowerCase()] || 1)); };
const cards = [...document.querySelectorAll('ytd-search ytd-video-renderer, ytd-search yt-lockup-view-model, ytd-search ytm-shorts-lockup-view-model')].filter(c => !c.closest('ytd-display-ad-renderer, ytd-ad-slot-renderer'));
cards.map(c => { const L = c.innerText.split('\n').map(s => s.trim()).filter(Boolean);
  const parts = (L.find(s => /views?/i.test(s)) || '').split(/\s*[•·|]\s*/);
  const a = c.querySelector('a[href*="/watch"], a[href*="/shorts/"]'); const ch = c.querySelector('a[href^="/@"]');
  return { title: (c.querySelector('#video-title, h3, [title]')?.textContent || L[0]).trim().slice(0, 100), channel: ch?.textContent.trim() || '', channelUrl: ch?.href,
           views: num(parts.find(p => /view/i.test(p)) || L.find(s => /^[\d.,]+\s*[kKmMbB]?$/.test(s))),
           age: parts.find(p => /ago|hour|day|week|wk|month|mo\b/i.test(p)) || L.find(s => /ago$/.test(s)) || '', url: a?.href?.split('&')[0] };
}).filter(v => v.url).sort((a, b) => b.views - a.views).slice(0, 15);
```

Report a short table to the user: views, age, channel, title, and one line on why it might be working. Then:
- open the 2-3 best ones with analyze-online.md and section B, and file them as reference cards;
- note channels that show up more than once: they are candidates for section C.

Views against age is the signal. 20k views in 2 weeks on a small channel beats 200k in a month on a giant one.

## B. Listen: the full transcript

Open the video as `https://www.youtube.com/watch?v=<id>`. For a Short, use the same id on a `/watch` URL instead
of `/shorts/`. Then run this. It hooks the player's own caption request, because a direct `fetch` of the caption URL
now returns empty. It reloads the captions module and keeps the JSON the player receives.

```js
window.__txRaw = null;
if (!window.__txHooked) { window.__txHooked = true;
  const of = window.fetch; window.fetch = async function (...a) { const r = await of.apply(this, a); try { const u = (a[0] && a[0].url) || String(a[0]); if (u.includes('/api/timedtext')) r.clone().text().then(t => { if (t) window.__txRaw = t; }); } catch (e) {} return r; };
  const oo = XMLHttpRequest.prototype.open; XMLHttpRequest.prototype.open = function (m, u, ...r) { this.__u = u; return oo.call(this, m, u, ...r); };
  const os = XMLHttpRequest.prototype.send; XMLHttpRequest.prototype.send = function (...a) { if (String(this.__u).includes('/api/timedtext')) this.addEventListener('load', () => { if (this.responseText) window.__txRaw = this.responseText; }); return os.apply(this, a); };
}
const p = document.getElementById('movie_player');
p.unloadModule('captions'); await new Promise(r => setTimeout(r, 500)); p.loadModule('captions');
p.setOption && p.setOption('captions', 'track', { languageCode: 'en' });   // or the video's language: 'pt', 'es'...
for (let i = 0; i < 20 && !window.__txRaw; i++) await new Promise(r => setTimeout(r, 500));
p.pauseVideo();
let lines = []; if (window.__txRaw) { const j = JSON.parse(window.__txRaw);
  lines = (j.events || []).filter(e => e.segs).map(e => [+(e.tStartMs / 1000).toFixed(1), e.segs.map(s => s.utf8).join('').replace(/\n/g, ' ').trim()]).filter(l => l[1]); }
window.__tx = lines;
({ got: !!window.__txRaw, lines: lines.length, words: lines.map(l => l[1]).join(' ').split(/\s+/).length, first: lines.slice(0, 8) });
```

- For a long video, read it in pieces: `window.__tx.slice(0, 150)`, then `slice(150, 300)` and so on. Or join it
  with timestamps every ~30 s to save room.
- `got: false` means the video has no captions, not even auto ones (`asr`). Fall back to the description, the
  on-screen captions in the contact sheet, and the comments.
- Auto captions mishear names and brands. Check them against the title and the description.

What to take from the words, for a reference card:
- **Hook line**: the first sentence, word for word, and how many seconds it takes.
- **Structure**: where the promise, the proof, the turn and the call to action land, as timestamps.
- **Words per second**: talking pace. About 2.5-3.5 is normal; fast shorts run at 4 or more.
- **Retention lines**: "but here's the thing", open loops, numbers, stakes.
- **The ask**: what they ask the viewer to do, and when.

Never copy their script. Take the structure and the timing, then write our own words.

## C. Study a channel (a creator's formula)

1. Open `https://www.youtube.com/@<handle>/videos`, or `/shorts` for vertical videos. Scroll to load about 30-60
   items, then list them and sort by views:
   ```js
   for (let i = 0; i < 4; i++) { window.scrollTo(0, document.documentElement.scrollHeight); await new Promise(r => setTimeout(r, 1500)); }
   const num = s => { const m = /([\d.,]+)\s*([kKmMbB]?)/.exec(s || ''); if (!m) return 0; const n = parseFloat(m[1].replace(',', '.')); return Math.round(n * ({ k: 1e3, m: 1e6, b: 1e9 }[m[2].toLowerCase()] || 1)); };
   [...document.querySelectorAll('ytd-rich-item-renderer')].map(e => { const L = e.innerText.split('\n').map(s => s.trim()).filter(Boolean);
     const vi = L.findIndex(s => /^[\d.,]+\s*[kKmMbB]?(\s*views?)?$/.test(s));
     return { title: L.find(s => s.length > 12 && !/^\d+:\d+$/.test(s)), length: L.find(s => /^\d+:\d+(:\d+)?$/.test(s)), views: vi >= 0 ? num(L[vi]) : 0, age: vi >= 0 ? L[vi + 1] : '', url: e.querySelector('a[href*="watch"], a[href*="shorts"]')?.href?.split('&')[0] };
   }).sort((a, b) => b.views - a.views);
   ```
   Some channels have a "Popular" chip on this page; many don't, so sorting yourself is the reliable way.
2. Pick the **top 5 by views, plus 2 recent ones**. The recent ones show what the formula is now, not what worked
   years ago. Run analyze-online.md (sheet + cuts) and section B on each.
3. Write down what repeats across the top 5. That is the formula:
   - hook type and first line;
   - length;
   - shot rhythm;
   - caption style;
   - the thumbnail and title pattern;
   - the structure (as timestamps);
   - the call to action;
   - recurring sounds and formats.
   Also note what the top videos do that the weak ones don't.
4. File it:
   - a **creator card** `creators/<handle>.md` from [../library/creators/_template.md](../library/creators/_template.md):
     the formula, the numbers, links to the reference cards and what not to copy;
   - a reference card for each video you measured (as usual);
   - the style card: add the creator, and widen or narrow `target_*` when the numbers justify it;
   All of these go in the user's memory home (library/README.md), never in the skill folder.
5. **A tutorial channel** (editing, motion design, ads, brand building) teaches methods, not a look. Put each method
   that fits into the style card it improves (`memory.py adapt styles NAME` first).
   Name the tools they use and how each maps to what's here (CapCut keyframe → `editkit` move, AE plugin → EffectCraft
   effect). Some tools have no match; say so.

Report back in 4-6 lines: what the channel's formula is, the numbers, what we'll reuse and where it went.

## Gotchas (learned 2026-12-11)
- **A JavaScript call times out after 45 s.** Measuring a whole video (transcript, then cuts, then a contact sheet)
  takes longer. Start it without `await`, as `run().then(r => window.__study = r)`, then poll `window.__study`
  every ~35 s.
- **Results load late.** After `navigate`, wait until a result card exists before reading:
  `ytd-search yt-lockup-view-model, ytd-search ytd-video-renderer, ytd-search ytm-shorts-lockup-view-model`.
  An empty list usually means the page wasn't ready yet.
- **Shorts cards have no channel name** in search results. Open the video and read
  `ytd-video-owner-renderer a[href^="/@"]`.
- **Re-using a snippet across pages:** `window` variables are lost when you navigate. Send
  the snippet again on each page (see analyze-online.md section 2b).
- **Search results lean towards the browser's region.** For a European or US audience, add the market to the words
  (e.g. `coffee shop uk`) and say so in the report.
- **Music-only videos:** the transcript is just song lyrics. Note "music only, no voice" and don't quote the lyrics.

## Limits
- Watching is from frames and words. Music and sound effects are not in the transcript: the transcript marks them
  only as `[Music]`. Describe the sound only if the user asks; see analyze-online.md section 3.
- Take structure, timing and technique only. Never copy scripts, characters, music, footage, slogans or a
  signature look (see the library README).
- Don't sign in, subscribe, like or comment on anything.
