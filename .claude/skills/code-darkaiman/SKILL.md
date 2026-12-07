---
name: code-darkaiman
description: The "code darkaiman" video-editing style. Edits a presentation or talking-head video into a premium documentary and TV-news piece with HyperFrames, keeping the speakers visible with their original voices, and filling the frame with motion graphics, real photos, data visuals, subtitles, ducked music and SFX. Use when the user says "code darkaiman", "edit cara code darkaiman", "style darkaiman", or asks to edit a video like the Indonesia FDI video.
---

# Code darkaiman: documentary edit style

When the user says **"edit nie cara code darkaiman"** (or similar), edit their video in this style. Work from the full reference brief in `original-brief.md`, which is the brief from the first edit, and apply it to the new topic.

The reference implementation is in `indonesia-fdi-video/` in this repo:

- `tools/gen.py`: generator for every composition and layout
- `tools/beats.py`: the edit plan
- `tools/mix.py`: audio mix
- `tools/render.sh` and `tools/seq.sh`: chunked render
- `tools/finalize.sh`: concat, mux and encode

Copy the tools and adapt them; don't rebuild from scratch.

## The style, in one breath

- Premium international economic documentary crossed with TV news.
- Dark navy (#0A1426) and charcoal, white (#F3F6FA), teal accent (#21C7D0), muted (#9AA8BF). Inter font, bold, tracked tags.
- **Every spoken idea gets a visual, at the moment it's said, and disappears when the speaker moves on.** The visuals are:
  - real photos with a slow Ken Burns move
  - keyword reveals
  - stat counters
  - bar, line and pie charts
  - maps with markers
  - diagrams and process flows
  - quotes
  - lists
- Speakers stay on screen and are never covered. Their original voices and order are kept untouched.
- Layouts change with the topic:
  - solo (speaker left, graphics right)
  - punch-in
  - split (speaker plus a photo box)
  - PIP (full-frame photo with the speaker in a framed box)
- Transitions: push, masked slide and short dissolve only. No flashy effects.

## Must-haves

1. **Hook / cold open** (~16 s, no speech): a punchy 4-beat sequence built from the strongest facts in the script, ending in a title reveal with a riser and an impact.
2. **Section cards** for each speaker:
   - big number "01"
   - "Section 01 of 04"
   - the section keyword
   - the name and role, exactly as the user gives them
   - whoosh plus a soft impact
3. **Lower-third** with the speaker's name at the start of each section.
4. **Face-tracked reframing.** Run OpenCV Haar per second (`faces.py`), scale so the face is about 185 px tall, and keep it in the safe zone for each layout.
5. **Hide burned-in captions** in the source with a navy gradient band inside the video's transform group.
6. **New subtitles:** corrected transcript (faster-whisper word timestamps plus a manual corrections dictionary), at most 44 characters per cue, placed in the right zone, on a dark pill. A cue never overlaps the next one.
7. **Facts only from the script.** Every number, date, company and name on screen must be something a speaker says (or is in the user's script or infographic). Never invent data.
8. **Ending:**
   - montage
   - takeaway quoted from the script
   - title card with all the names
   - credits page with photo licences
   - fade out
9. **Audio:**
   - Speech gain-matched per speaker to about −16 LUFS, with no other processing.
   - Music beds about 15–18 dB under speech, sidechain-ducked.
   - Opener and ending cues louder.
   - Whoosh on layout changes, impact on title reveals.
   - Final mix at −16 LUFS integrated.
10. **Export:** 1920×1080, 30 fps, H.264 yuv420p plus AAC, `+faststart`.

## Workflow

1. **Get the video.** Use a Google Drive link set to "Anyone with the link", downloaded via `drive.usercontent.google.com/download?id=…&confirm=t`. Ask for the speaker names and roles, and the script or infographic if one exists.
2. **Transcribe** with faster-whisper medium.en and word timestamps. Fix names and terms by hand. Find the section boundaries where the speakers hand over.
3. **Face-track** with `faces.py`.
4. **Plan the beats** in `beats.py`: one beat per spoken idea, with time anchors from the word timestamps. Vary the layouts.
5. **Find photos:**
   - Use real Creative Commons and public-domain images from the Wikimedia Commons API and Openverse (Flickr, non-ND licences).
   - Check every image visually with a contact sheet. Reject images with text or protest banners, wrong places, AI-generated images, and logos.
   - Log the licences for CREDITS.
6. **Generate** with `gen.py`, run `npx hyperframes lint`, then `npx hyperframes snapshot --at …` per section. Fix overlaps and clipping.
7. **Render** in 54-second chunks, **one at a time** (parallel renders thrash on 4 cores and share a lock). Use `-q delivery --sdr` with `HYPERFRAMES_BROWSER_PATH` set to the chrome-headless-shell.
8. **Mix** with `mix.py`, building the voice, music and sfx stems separately, then **finalize** with `finalize.sh`.
9. **Final checks:**
   - Check audio sync by cross-correlating against the source.
   - Make a frame contact sheet for the whole video.
   - Run loudness checks.
   - Make sure the delivered file is under 400 MB for chat (re-encode at about 4.4 Mbps if needed). Keep the video out of git, which has a 100 MB per-file limit.

## Hard-won lessons

- **Phone footage is often HLG HDR.** HyperFrames then auto-promotes to HDR, draws the video as a separate layer (which ignores the clip-paths and the caption mask) and renders about 10× slower. Always tone-map to SDR BT.709 first:
  `zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=contrast=0.86:saturation=0.78,fps=30`
  Then render with `--sdr`.
- **Keep skin natural.** The speakers want their faces to look like they do on the phone: no pink, bright or "beautified" skin. Mobius tone-mapping made faces pink and over-bright. Use hable plus `eq=contrast=0.86:saturation=0.78`, then compare face crops against a phone screenshot from the user before rendering.
- Never tween a `.clip` element itself; tween a child. Ids must be unique across compositions.
- Wikimedia rate-limits hard (HTTP 429). Use `Special:FilePath?width=1920` with backoff, and fall back to Openverse.
- Long ffmpeg graphs with `apad` + `atrim` can hang. Pad with `apad` and cap the duration with `-t` on the output instead.
- Kill a render only via its wrapper. Killing a parent cancels the child render (`render_cancelled_parent_exited`).
- The final runtime follows the speech. Never cut what the speakers say to hit a target length. Tell the user instead.
