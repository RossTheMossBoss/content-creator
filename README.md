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

To see what is installed, run `python -I apps.py` in the `scripts` folder.

It needs Claude Code on your own computer, because it runs these apps. It was tested on Windows 11. Mac and Linux are
untested.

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

MIT, see [LICENSE](LICENSE). It covers this skill, not the apps it uses, which have their own terms.
