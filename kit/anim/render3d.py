"""Render an episode in the 3D look with camera moves and soft transitions.
usage: python3 render3d.py <episode_dir> [out.mp4] [preview t1 t2 ...]
<episode_dir> must contain build2.py and lines/*.wav (and music.py for the soundtrack)."""
import sys, os, math, subprocess, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import chars as C  # 3D characters; build2's "from chars import *" will reuse this module
from PIL import Image

ep = os.path.abspath(sys.argv[1]); os.chdir(ep)
spec = importlib.util.spec_from_file_location("B", os.path.join(ep, "build2.py"))
B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
W, H, FPS = B.W, B.H, B.FPS

FOCUS = {"cemil": 300, "ahmet": 800, "bidik": 560}
def camera(im, seg, local, dur):
    shot = seg["shot"]
    p = min(max(local / max(dur, 0.1), 0), 1)
    p = p * p * (3 - 2 * p)
    if shot.startswith("wide"):
        z = 1.0 + 0.07 * p
        fx, fy = FOCUS.get(seg["spk"], 540), 1150
    elif shot == "close":
        z, fx, fy = 1.0 + 0.03 * p, 540, 1100
    elif shot == "end":
        z, fx, fy = 1.0 + 0.04 * p, 540, 1000
    else:
        z, fx, fy = 1.0 + 0.025 * p, 540, 900
    # tiny handheld sway
    fx += 6 * math.sin(local * 1.7); fy += 5 * math.sin(local * 1.3 + 1)
    cw, ch = W / z, H / z
    x0 = min(max(fx - cw / 2, 0), W - cw); y0 = min(max(fy - ch / 2, 0), H - ch) * 0.15  # keep the top (badge, bubbles) in frame
    if z < 1.001 and abs(x0) < 1 and abs(y0) < 1:
        return im
    return im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))

def seg_index(tt):
    idx = 0
    for i, s in enumerate(B.timeline):
        if tt >= s["start"] - B.GAP * 0.5: idx = i
    return idx

def render_frame(fi, state):
    tt = fi / FPS
    C.T = tt
    i = seg_index(tt); seg = B.timeline[i]
    nxt = B.timeline[i + 1]["start"] - B.GAP * 0.5 if i + 1 < len(B.timeline) else B.DUR
    start = seg["start"] - B.GAP * 0.5 if i > 0 else 0
    im = camera(B.frame(fi), seg, tt - start, nxt - start)
    # soft 5-frame cross-dissolve on shot changes
    if state.get("shot_i") is not None and state["shot_i"] != i and B.timeline[state["shot_i"]]["shot"] != seg["shot"]:
        state["from"], state["k"] = state["last"], 0
    state["shot_i"] = i
    if state.get("from") is not None and state.get("k", 99) < 5:
        a = (state["k"] + 1) / 6
        im = Image.blend(state["from"], im, a); state["k"] += 1
    state["last"] = im
    return im

if __name__ == "__main__":
    if len(sys.argv) > 3 and sys.argv[3] == "preview":
        for t in [float(a) for a in sys.argv[4:]]:
            render_frame(int(t * FPS), {}).resize((360, 640)).save(f"p3d_{t:.1f}.png")
        sys.exit()
    out = sys.argv[2] if len(sys.argv) > 2 else "video3d.mp4"
    nf = int(B.DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                          "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    st = {}
    for fi in range(nf):
        p.stdin.write(render_frame(fi, st).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    print("frames", nf)
