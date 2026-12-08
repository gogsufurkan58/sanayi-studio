import subprocess, os
def segs(names, start, events, end):
    pts = [start] + events + [end]
    return [(n, round(pts[k+1]-pts[k], 3)) for k, n in enumerate(names)]
scenes = [
 ("s1", segs(["s1_0","s1"], 0, [1.15], 2.9)),
 ("s2", segs(["s2_0","s2"], 2.9, [5.4], 9.3)),
 ("s3", segs(["s3_0","s3"], 9.3, [11.72], 14.6)),
 ("s4", segs(["s4_0","s4"], 14.6, [16.75], 20.0)),
 ("s5", segs(["s5_0","s5"], 20.0, [22.05], 25.6)),
 ("s6", segs(["s6_0","s6_1","s6_2","s6_3","s6_4"], 25.6, [27.46, 28.5, 29.32, 29.9], 30.45)),
 ("s7", segs(["s7_0","s7_1","s7_2","s7_3","s7_4","s7_5"], 30.45, [32.1, 33.24, 34.69, 36.0, 37.19], 39.2)),
 ("s8", segs(["s8"], 39.2, [], 43.5)),
]
os.makedirs("parts", exist_ok=True)
lst = []
for name, segs in scenes:
    cmd = ["ffmpeg", "-y", "-v", "error"]
    fl = []
    for k, (png, d) in enumerate(segs):
        cmd += ["-framerate", "30", "-i", f"frames/{png}.png"]
        fl.append(f"[{k}:v]format=yuv420p,loop=-1:1,trim=duration={d},setpts=PTS-STARTPTS[v{k}]")
    fl.append("".join(f"[v{k}]" for k in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=0,fade=t=in:st=0:d=0.2:color=0x0e1016[out]")
    tmp = f"parts/tmp_{name}.mp4"
    cmd += ["-filter_complex", ";".join(fl), "-map", "[out]", "-r", "30", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp]
    subprocess.run(cmd, check=True); os.rename(tmp, f"parts/{name}.mp4")
    lst.append(f"file 'parts/{name}.mp4'")
open("list.txt", "w").write("\n".join(lst) + "\n")
subprocess.run("ffmpeg -y -v error -f concat -safe 0 -i list.txt -c copy video_only.mp4", shell=True, check=True)
fc = ("[1:a]aformat=sample_rates=44100:channel_layouts=stereo,apad,atrim=0:43.5,asplit=2[vo][sc];"
      "[2:a]volume=0.55[mu];[mu][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=350[duck];"
      "[3:a]volume=0.8[fx];"
      "[vo]volume=1.0[v];[v][duck][fx]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.95[a]")
subprocess.run(["ffmpeg","-y","-v","error","-i","video_only.mp4","-i","voice.mp3","-i","music.wav","-i","sfx.wav",
  "-filter_complex",fc,"-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-t","43.5","-movflags","+faststart","sms_dolandiricilik_tiktok.mp4"],check=True)
