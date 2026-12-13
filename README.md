# Content creator: a skill for Claude Code that learns your taste

Ask for a video, a song or an image in plain words. Claude plans it, makes it on your own computer, checks it and
remembers what you liked, so the next one starts closer to what you want.

> "Make a 15 second reel from these clips, for Instagram."
> "Too fast. And I don't like that music."
> "Now one for the new menu."

The third request already follows what you said in the second.

## Install

1. Put the `content-creator` folder in your skills folder:
   - Windows: `C:\Users\<you>\.claude\skills\`
   - Mac or Linux: `~/.claude/skills/`
2. Install Python 3 and the packages:
   `python -m pip install numpy opencv-python pillow imageio-ffmpeg`
3. Install the apps you need:

| App | For | Get it |
|---|---|---|
| EffectCraft | videos, animation, editing your footage (start with this one) | https://getartcraft.com/apps/effectcraft |
| SoundCraft | music | https://getartcraft.com/apps/soundcraft |
| FilmCraft | voice-over | https://getartcraft.com/apps/filmcraft |
| PhotoCraft | thumbnails and posters | https://getartcraft.com/apps/photocraft |
| Blender | real 3D (optional) | https://www.blender.org/download/ |

4. Start a new Claude Code session and ask for something, or type `/content-creator`.

To see your version of the skill and what is installed, run `python -I apps.py` in the `scripts` folder.

**To update**, delete the old `content-creator` folder from your skills folder and put the new one in its place. What it
learned about you is kept somewhere else, so you don't lose it. If you changed files inside the folder yourself, copy them
first. [What's new](CHANGELOG.md) lists the changes.

It needs Claude Code on your own computer, because it runs these apps. It was tested on Windows 11. On Mac
and Linux only the scripts' own tests have been run, not the creative apps.

## What it costs, and selling what you make

Checked on 13 December 2026 in each project's own licence or website. Terms can change, so follow the links before you
rely on them.

| What | Cost | Licence | Paid work allowed? |
|---|---|---|---|
| This skill | free | MIT | yes |
| [EffectCraft](https://github.com/storytold/effectcraft), [SoundCraft](https://github.com/storytold/soundcraft), [FilmCraft](https://github.com/storytold/filmcraft), [PhotoCraft](https://github.com/storytold/photocraft) | free | MIT or Apache-2.0, your choice | yes |
| [Blender](https://www.blender.org/about/license/) | free | GNU GPL | yes |
| [Kokoro voices](https://huggingface.co/hexgrad/Kokoro-82M) in FilmCraft (optional) | free | Apache-2.0 | yes |
| Python packages | free | BSD, MIT-style and Apache-2.0; the FFmpeg program inside `imageio-ffmpeg` is GPL | yes |
| Claude Code | **paid**: not in Claude's free plan | [plans and prices](https://claude.com/pricing) | see Anthropic's terms |

- **You don't need an ArtCraft subscription.** Their [paid plans](https://getartcraft.com/pricing) buy credits for AI-generated
  images and video, and the skill works without them. If you connect a paid generator yourself, Claude is told to ask before
  the first paid generation of a job.
- **These licences cover the programs, not what you put into them.** For anything you sell or advertise with, you need the
  rights to the music, photos, clips, 3D models, logos and fonts you add, and permission from the people shown.
- **Fonts have their own licence.** Microsoft [allows](https://learn.microsoft.com/en-us/typography/fonts/font-faq) selling what
  you make with the fonts that come with Windows, unless the program you used is licensed only for home, student or
  non-commercial use. Don't share the font files themselves.
- **The ArtCraft name and logos are trademarks**, not open source. Don't use them as if they were yours.
- **The ArtCraft apps are young** and come without a warranty. Keep copies of your originals.

This is a summary, not legal advice.

## How it learns

- What you say becomes a rule: for one brand, one kind of video, or everything you make.
- What it only guesses stays marked as a guess until it comes up again.
- If you change your mind, the new rule replaces the old one.
- It looks at your last jobs so it doesn't give you the same video twice.
- Send it a video you like and it measures the pace and structure, without copying the content.

## Your privacy

What it learns is saved in a folder on your computer, `.content-creator` in your home folder. It isn't inside the skill, so
you can update or share the skill without sharing your memory. Claude reads it while it works for you, like any
other file you use with Claude.

Ask "what do you know about me?" to see it, or "forget that" to delete something.

## Credits

The app builders are Learning Machines LLC (ArtCraft apps) and the Blender Foundation. This skill is not affiliated
with them. Some craft rules and shot ideas are restated from
[video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) by Vincent Wei (Apache-2.0), and the list of
looks comes from studying [Lemo-Opuscar](https://github.com/lemomo-ai/lemo-opuscar) by Lemomo / LemoLab (its documents
are CC BY-NC 4.0; no text is copied). The videos in `library/references` belong to their creators: the cards hold only
measurements and notes.

## Tests

After changing a script, run `python -I tests/run.py --fast` (about 10 seconds, no apps needed). Without `--fast` it also
makes a real song, video and 3D model with the apps you have installed.

## Licence

MIT, see [LICENSE](LICENSE). It covers this skill. The apps have their own licences: see
[what it costs](#what-it-costs-and-selling-what-you-make).
