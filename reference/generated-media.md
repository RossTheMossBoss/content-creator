# Generated media: for what can't be made locally

An AI image or video generator can supply **raw material**: a scene, a new pose of a character, an animated move. The
edit, text, music and checks still happen here. Use whichever generator the user already has (a connected tool, or a
website they are signed in to). This is optional: most jobs don't need it.

## When to use it
- **Good for:** illustrated scenes and backgrounds, a new pose or angle of the user's own character, real character
  animation (walking, sipping) rather than cut-out motion.
- **Not for:**
  - text of any kind: add titles, captions and signs here, in the user's font;
  - the real product: always the real photo or footage;
  - finished edits;
  - real people, unless the person agreed to it.

## Permission and cost
- **Ask before the first paid generation of a job**: say which images or clips, and the cost or credits as the service
  shows them. A yes covers that list, not later ones.
- Never create an account, buy credits, publish or schedule.
- Plan the whole job first, so credits only go to pieces that will be used. Check the balance before and after, and
  report what was spent.

## Prompting that worked
- **Image first, then animate it.** Get a clean, checked still, then image-to-video. Video straight from text drifts.
- **A character clip starts from a full-body still.** If the still shows only the head, the generator invents the body.
- **One action per clip.** Two actions in 5 s blur together.
- **Plain solid background** and no camera move when the clip will be cut out.
- Describe what you want, not what to avoid: naming the unwanted thing often brings it in.
- Keep clothes on from the first frame. Dressing on screen usually melts. If it is needed, make key poses (head in,
  head out, hem down) and animate between them here.
- To swap a character in an existing scene, blur the old one out first and give the new one as the only reference.

## Check everything it returns
- The character matches the reference: face, colours, proportions, in every frame.
- No invented details on products or clothes: logos, cords, pockets, text.
- No warped hands, melting edges, sliding feet or objects that change.
- **Stutter:** some clips repeat each frame (12 fps inside 24) or freeze. Measure duplicates before speeding a clip up.
- Trim to the clean frames (`cut.py` `"from"` and `"dur"`) or don't use it.
- Run `analyze.py` on the clip and look at the frames sheet.
