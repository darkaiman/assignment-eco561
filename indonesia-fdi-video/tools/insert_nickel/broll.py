"""Cut the 9:16 nickel footage into a 16:9 b-roll edit for the insert segment."""
import subprocess, json
R = "/tmp/claude-0/s/317471920685/scratchpad"
SRC = f"{R}/ins/src.mp4"
# (out_start, out_end, src_a, src_b, crop_y_center)
EDL = [
 (0.0, 2.6, 139.4, 142.3, .5), (2.6, 6.8, 34.25, 38.4, .55), (6.8, 11.6, 30.25, 34.1, .5),
 (11.6, 15.6, 104.2, 107.6, .45), (15.6, 20.0, 107.75, 112.0, .5), (20.0, 24.2, 120.15, 124.35, .5),
 (24.2, 28.3, 127.85, 130.75, .45), (28.3, 31.4, 49.8, 53.0, .6), (31.4, 34.7, 54.2, 56.9, .75),
 (34.7, 38.9, 45.35, 49.65, .45), (38.9, 42.0, 100.7, 104.05, .3), (42.0, 46.0, 60.4, 64.7, .4),
 (46.0, 50.0, 115.8, 120.0, .45), (50.0, 53.4, 23.95, 27.2, .45), (53.4, 56.4, 27.3, 30.1, .5),
 (56.4, 59.5, 38.55, 41.15, .5), (59.5, 62.5, 4.05, 7.1, .5), (62.5, 66.0, 112.15, 115.7, .6),
 (66.0, 69.6, 72.7, 75.4, .55), (69.6, 73.3, 69.2, 72.6, .5), (73.3, 77.0, 134.95, 139.2, .4),
 (77.0, 80.0, 9.5, 12.5, .6),
]
import os
os.makedirs(f"{R}/nk/pc", exist_ok=True)
lst = []
for k, (o0, o1, a, b, yc) in enumerate(EDL):
    d = o1 - o0; sp = (b - a) / d
    y = int(round((1920 - 608) * yc / 2) * 2)
    vf = f"setpts=(PTS-STARTPTS)/{sp:.4f},crop=1080:608:0:{y},scale=1920:1080:flags=lanczos,unsharp=5:5:0.4,fps=30,setsar=1,format=yuv420p"
    out = f"{R}/nk/pc/{k:02d}.mp4"; lst.append(f"file '{out}'")
    subprocess.run(["ffmpeg","-y","-hide_banner","-loglevel","error","-ss",str(a),"-t",f"{b-a+0.1:.3f}","-i",SRC,"-vf",vf,"-frames:v",str(round(d*30)),"-an",
                    "-c:v","libx264","-crf","15","-preset","medium","-g","30",out], check=True)
    print(k, f"speed {sp:.2f}", flush=True)
open(f"{R}/nk/pc/list.txt","w").write("\n".join(lst)+"\n")
subprocess.run(["ffmpeg","-y","-hide_banner","-loglevel","error","-f","concat","-safe","0","-i",f"{R}/nk/pc/list.txt","-c","copy",f"{R}/nk/broll.mp4"], check=True)
json.dump(EDL, open(f"{R}/nk/edl.json", "w"))
