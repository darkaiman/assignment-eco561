# THE GLOBAL VIEW interlude

A 62.7 s serious montage built from a supplied nickel news clip (Business Insider and CNBC footage, reposted on TikTok by @substox). It is inserted into the team's final 12:28 edit after section 03 (Ainin Sofiya), at 547.42 s, just before the section 04 card.

- Footage prep: crop the 16:9 picture out of the 9:16 frame, cover the TikTok watermark for the first 5 s, upscale with lanczos, sharpen and grade darker.
- `mont_gen.py`: HyperFrames composition with an intro card, chapter labels, phrase subtitles, a slow push-in, a vignette and a fade to the section 04 navy.
- `mont_mix.py`: the clip's own audio, a low dark bed, and bass hits, matched to the film's loudness.
- `enc.sh`: splices everything and makes two files. One is Full HD best (HEVC 1080p50, ~3.65 Mb/s). The other is for WhatsApp (H.264 1080p30, 2.75 Mb/s).

The subtitles come from Whisper. One figure, "as high as 75%", was heard differently by different models (70, 75, 79), so check it against the clip.
