# What's new

The newest version comes first. To see which one you have, run `python -I apps.py` in the `scripts` folder.

In a number like 1.2.3, the last part goes up for fixes, the middle one for new features, and the first one when something
you already use changes and you need to do something about it.

## 1.0.1 (13 December 2026)

- The README explains how to install the skill for ChatGPT and Codex. This is untested: it was only tried with Claude Code.

## 1.0.0 (13 December 2026)

The first numbered version.

**What it does**

- Makes videos, songs, images, voice-overs and 3D shots on your own computer, with the ArtCraft apps and Blender.
- Cuts your own clips to the beat of a song, with captions.
- Measures the pace and structure of a video you like, without copying its content.
- Remembers what you like, for one brand, one kind of video or everything. A guess stays a guess until it comes up in
  another job, and you can see or delete what it knows.

**Fixed while testing, before this version**

- Cuts land on the beat. They used to come slightly early.
- You get a warning when the sound is too loud and may distort.
- Blender uses NVIDIA, AMD, Apple and Intel graphics cards. Before, it only looked for Intel ones.

**Safety**

- A program left in your media folder is never run in place of a real app.
- Edit lists can't carry hidden code or write outside the job folder.
- Text from websites and files is treated as material, not as orders.
- "Forget that" also removes the words from the backup.

**Added**

- 38 automatic tests. The ones that need no apps also run on Windows, Mac and Linux.
- What each app costs, and what its licence allows, in the [README](README.md#what-it-costs-and-selling-what-you-make).

**Known limits**

- The creative apps were only tested with this skill on Windows 11.
- Voice-over (FilmCraft) and image editing (PhotoCraft) have no automatic tests yet.
- Natural voices speak US English only.
