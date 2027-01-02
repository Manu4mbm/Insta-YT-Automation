#!/usr/bin/env python3
"""Time-lapse donut video for Mr. Dixit's LinkedIn data posts.

One donut, 2 to 4 slices, moving through dated snapshots: big period label in
the centre, one-line caption per snapshot, timeline along the bottom, and a
closing frame that shows where each slice started. House style from
claude/linkedin-system.md. 1080 x 1350, 30 fps, H.264, no audio.

Usage:
  python3 scripts/linkedin/donut_timelapse.py spec.json out.mp4 [--stills DIR]

spec.json:
{
  "title": "...", "subtitle": "...",
  "source": "Source: ...",            # footer, small
  "note": "...",                      # optional second footer line
  "centre_note": "as on 31 March",    # small line under the big label
  "slices": [{"key": "coal", "label": "Coal", "color": "#64748B", "icon": "coal"}, ...],
  "frames": [{"label": "2018", "tick": "2018", "values": {"coal": 57.3, ...},
              "caption": "...", "centre_note": "optional override"}, ...],
  "end_note_prefix": "was",           # closing frame: "was 57.3% in 2018"
  "seconds_per_step": 2.2, "intro_hold": 1.6, "end_hold": 4.5
}
Values are shares in percent, computed in code from the source figures.
Icons available: coal, sun, wind, drop, flame, atom, ship, barrel, pipe, none.
"""
import json, math, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, SS = 1080, 1350, 30, 2          # output size, fps, supersample
BG, INK, SLATE, CARD = "#F7F8FA", "#111827", "#64748B", "#FFFFFF"
TEAL = "#0F766E"
FONT_DIR = "/usr/share/fonts/opentype/inter/"
def font(w, size):
    return ImageFont.truetype(FONT_DIR + {"xb": "Inter-ExtraBold.otf", "b": "Inter-Bold.otf",
        "sb": "Inter-SemiBold.otf", "m": "Inter-Medium.otf", "r": "Inter-Regular.otf",
        "mi": "Inter-MediumItalic.otf"}[w], int(size * SS))

def rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def mix(c, w, t):  # blend colour c toward white by t
    a, b = rgb(c), rgb(w); return tuple(round(a[i] * (1 - t) + b[i] * t) for i in range(3))
def ease(t): return t * t * (3 - 2 * t) if t < 1 else 1.0
def S(v): return v * SS

# ---------- icons (own simple drawings, no logos) ----------
def icon(d, kind, cx, cy, s, col):
    cx, cy, s = S(cx), S(cy), S(s)
    c = rgb(col)
    if kind == "coal":
        for dx, dy, r in ((-0.32, 0.18, 0.34), (0.3, 0.2, 0.3), (0.0, -0.2, 0.32)):
            x, y, rr = cx + dx * s, cy + dy * s, r * s
            pts = [(x + rr * math.cos(a), y + rr * math.sin(a)) for a in [i * math.pi / 3 + 0.3 for i in range(6)]]
            d.polygon(pts, fill=c)
    elif kind == "sun":
        d.ellipse([cx - 0.32 * s, cy - 0.32 * s, cx + 0.32 * s, cy + 0.32 * s], fill=c)
        for i in range(8):
            a = i * math.pi / 4
            d.line([(cx + 0.45 * s * math.cos(a), cy + 0.45 * s * math.sin(a)),
                    (cx + 0.62 * s * math.cos(a), cy + 0.62 * s * math.sin(a))], fill=c, width=int(0.1 * s))
    elif kind == "wind":
        d.line([(cx, cy), (cx, cy + 0.7 * s)], fill=c, width=int(0.09 * s))
        for i in range(3):
            a = -math.pi / 2 + i * 2 * math.pi / 3
            ex, ey = cx + 0.6 * s * math.cos(a), cy + 0.6 * s * math.sin(a)
            px, py = -math.sin(a) * 0.09 * s, math.cos(a) * 0.09 * s
            d.polygon([(cx + px, cy + py), (ex, ey), (cx - px, cy - py)], fill=c)
        d.ellipse([cx - 0.09 * s, cy - 0.09 * s, cx + 0.09 * s, cy + 0.09 * s], fill=c)
    elif kind == "drop":
        d.ellipse([cx - 0.36 * s, cy - 0.05 * s, cx + 0.36 * s, cy + 0.67 * s], fill=c)
        d.polygon([(cx, cy - 0.6 * s), (cx - 0.34 * s, cy + 0.2 * s), (cx + 0.34 * s, cy + 0.2 * s)], fill=c)
    elif kind == "flame":
        d.ellipse([cx - 0.34 * s, cy - 0.05 * s, cx + 0.34 * s, cy + 0.6 * s], fill=c)
        d.polygon([(cx + 0.05 * s, cy - 0.62 * s), (cx - 0.34 * s, cy + 0.25 * s), (cx + 0.34 * s, cy + 0.25 * s)], fill=c)
    elif kind == "atom":
        for a in (0, 60, 120):
            el = Image.new("L", (int(1.4 * s), int(1.4 * s)), 0)
            ImageDraw.Draw(el).ellipse([0.1 * s, 0.5 * s, 1.3 * s, 0.9 * s], outline=255, width=int(0.07 * s))
            el = el.rotate(a, resample=Image.BICUBIC)
            d._image.paste(Image.new("RGB", el.size, c), (int(cx - 0.7 * s), int(cy - 0.7 * s)), el)
        d.ellipse([cx - 0.1 * s, cy - 0.1 * s, cx + 0.1 * s, cy + 0.1 * s], fill=c)
    elif kind == "barrel":
        d.rounded_rectangle([cx - 0.36 * s, cy - 0.5 * s, cx + 0.36 * s, cy + 0.5 * s], radius=int(0.12 * s), fill=c)
        for yy in (-0.2, 0.2):
            d.line([(cx - 0.36 * s, cy + yy * s), (cx + 0.36 * s, cy + yy * s)], fill=(255, 255, 255), width=int(0.06 * s))
    elif kind == "pipe":
        d.rounded_rectangle([cx - 0.6 * s, cy - 0.16 * s, cx + 0.6 * s, cy + 0.16 * s], radius=int(0.08 * s), fill=c)
        for xx in (-0.6, 0.6):
            d.rectangle([cx + xx * s - 0.06 * s, cy - 0.28 * s, cx + xx * s + 0.06 * s, cy + 0.28 * s], fill=c)
    elif kind == "ship":
        d.polygon([(cx - 0.65 * s, cy), (cx + 0.65 * s, cy), (cx + 0.45 * s, cy + 0.35 * s), (cx - 0.5 * s, cy + 0.35 * s)], fill=c)
        d.rectangle([cx - 0.35 * s, cy - 0.3 * s, cx + 0.05 * s, cy], fill=c)

# ---------- layout ----------
CX, CY, R, RIN = 540, 650, 390, 180      # donut centre, outer and inner radius
GAP_DEG, EXPLODE = 1.6, 9

def slice_layout(values, keys):
    """Start at 12 o'clock, clockwise, in spec order."""
    tot = sum(values[k] for k in keys)
    a, out = -90.0, []
    for k in keys:
        span = 360.0 * values[k] / tot
        out.append((k, a, a + span))
        a += span
    return out

def draw_text_c(d, xy, txt, f, fill, anchor="mm"):
    d.text((S(xy[0]), S(xy[1])), txt, font=f, fill=fill, anchor=anchor)

def render_frame(spec, vals, fr_label, centre_note, caption, prog, leader, end_t, first_vals, first_label):
    img = Image.new("RGB", (S(W), S(H)), BG)
    d = ImageDraw.Draw(img)
    keys = [s["key"] for s in spec["slices"]]
    meta = {s["key"]: s for s in spec["slices"]}

    # title block
    draw_text_c(d, (W / 2, 92), spec["title"], font("xb", 50), INK)
    draw_text_c(d, (W / 2, 146), spec["subtitle"], font("m", 25), SLATE)

    # soft shadow under the ring
    sh = Image.new("L", img.size, 0)
    ImageDraw.Draw(sh).ellipse([S(CX - R), S(CY - R + 14), S(CX + R), S(CY + R + 14)], fill=70)
    sh = sh.filter(ImageFilter.GaussianBlur(S(18)))
    img.paste(Image.new("RGB", img.size, mix(INK, "#FFFFFF", 0.85)), (0, 0), sh)
    d = ImageDraw.Draw(img)

    lay = slice_layout(vals, keys)
    for k, a0, a1 in lay:
        col = meta[k]["color"]
        mid = math.radians((a0 + a1) / 2)
        ox, oy = CX + EXPLODE * math.cos(mid), CY + EXPLODE * math.sin(mid)
        g = min(GAP_DEG, (a1 - a0) / 3)
        b0, b1 = a0 + g / 2, a1 - g / 2
        n = max(8, int((b1 - b0) * 1.5))
        outer = [(S(ox + R * math.cos(math.radians(b0 + (b1 - b0) * i / n))),
                  S(oy + R * math.sin(math.radians(b0 + (b1 - b0) * i / n)))) for i in range(n + 1)]
        inner = [(S(ox + RIN * math.cos(math.radians(b1 - (b1 - b0) * i / n))),
                  S(oy + RIN * math.sin(math.radians(b1 - (b1 - b0) * i / n)))) for i in range(n + 1)]
        d.polygon(outer + inner, fill=mix(col, "#FFFFFF", 0.72), outline=rgb(col), width=S(3))
    # white card in the centre for the period label
    d.ellipse([S(CX - RIN + 14), S(CY - RIN + 14), S(CX + RIN - 14), S(CY + RIN - 14)], fill=CARD)

    # centre text
    draw_text_c(d, (CX, CY - 22), fr_label, font("xb", 84 if len(fr_label) <= 4 else 60), INK)
    draw_text_c(d, (CX, CY + 40), centre_note, font("m", 21), SLATE)
    if caption:
        draw_text_c(d, (CX, CY + 80), caption, font("mi", 22), TEAL)

    # slice labels
    for k, a0, a1 in lay:
        m = meta[k]; span = a1 - a0; mid = math.radians((a0 + a1) / 2)
        tier = 2 if span >= 44 else (1 if span >= 26 else 0)
        big = tier > 0
        rr = (R + RIN) / 2 + 8 if big else R + 80
        lx, ly = CX + rr * math.cos(mid), CY + rr * math.sin(mid)
        lx = max(110, min(W - 110, lx))
        fs_pct, fs_lab, isz = {2: (56, 27, 30), 1: (40, 22, 24), 0: (36, 21, 22)}[tier]
        icon(d, m.get("icon", "none"), lx, ly - (fs_pct * 0.5 + fs_lab + isz * 0.9), isz, m["color"])
        draw_text_c(d, (lx, ly - fs_pct * 0.5 - fs_lab * 0.35), m["label"], font("sb", fs_lab), INK)
        draw_text_c(d, (lx, ly + fs_pct * 0.2), f"{vals[k]:.1f}%", font("xb", fs_pct), INK)
        yb = ly + fs_pct * 0.2 + fs_pct * 0.62
        if k == leader:
            f = font("b", 17); tw = d.textlength("LARGEST", font=f) / SS
            d.rounded_rectangle([S(lx - tw / 2 - 12), S(yb - 2), S(lx + tw / 2 + 12), S(yb + 26)], radius=S(14), fill=rgb(TEAL))
            draw_text_c(d, (lx, yb + 12), "LARGEST", f, "#FFFFFF")
            yb += 34
        if end_t > 0:
            a = int(255 * end_t)
            tl = Image.new("RGBA", img.size, (0, 0, 0, 0)); td = ImageDraw.Draw(tl)
            td.text((S(lx), S(yb + 12)), f"{spec.get('end_note_prefix', 'was')} {first_vals[k]:.1f}% in {first_label}",
                    font=font("mi", 19 if tier == 2 else 16), fill=rgb(SLATE) + (a,), anchor="mm")
            img.paste(tl, (0, 0), tl); d = ImageDraw.Draw(img)

    # timeline
    ticks = [f.get("tick", f["label"]) for f in spec["frames"]]
    x0, x1, ty = 110, W - 110, 1172
    d.line([(S(x0), S(ty)), (S(x1), S(ty))], fill=mix(SLATE, "#FFFFFF", 0.6), width=S(4))
    n = len(ticks) - 1
    px = x0 + (x1 - x0) * prog / n
    d.line([(S(x0), S(ty)), (S(px), S(ty))], fill=rgb(TEAL), width=S(6))
    for i, t in enumerate(ticks):
        x = x0 + (x1 - x0) * i / n
        done = i <= prog + 1e-6
        d.ellipse([S(x - 5), S(ty - 5), S(x + 5), S(ty + 5)], fill=rgb(TEAL) if done else mix(SLATE, "#FFFFFF", 0.5))
        draw_text_c(d, (x, ty + 30), t, font("sb" if done else "m", 19), INK if done else mix(SLATE, "#FFFFFF", 0.3))
    d.ellipse([S(px - 13), S(ty - 13), S(px + 13), S(ty + 13)], fill=CARD, outline=rgb(TEAL), width=S(5))

    # footer
    draw_text_c(d, (W / 2, 1262), spec["source"], font("r", 18), SLATE)
    if spec.get("note"):
        draw_text_c(d, (W / 2, 1290), spec["note"], font("r", 18), SLATE)
    return img.resize((W, H), Image.LANCZOS)

def timeline(spec):
    """Yield per-frame state."""
    fr, keys = spec["frames"], [s["key"] for s in spec["slices"]]
    step, move = spec.get("seconds_per_step", 2.2), spec.get("move_fraction", 0.62)
    first = fr[0]
    def state(i, t):
        a, b = fr[i], fr[min(i + 1, len(fr) - 1)]
        e = ease(t)
        vals = {k: a["values"][k] + (b["values"][k] - a["values"][k]) * e for k in keys}
        cur = b if t >= 0.5 else a
        lead = max(keys, key=lambda k: vals[k])
        return vals, cur, lead, i + e
    for _ in range(int(spec.get("intro_hold", 1.6) * FPS)):
        v, c, l, p = state(0, 0); yield v, c, l, p, 0
    for i in range(len(fr) - 1):
        nfr = int(step * FPS); nm = int(step * move * FPS)
        for j in range(nfr):
            v, c, l, p = state(i, min(1.0, j / nm)); yield v, c, l, p, 0
    ne = int(spec.get("end_hold", 4.5) * FPS)
    for j in range(ne):
        v, c, l, p = state(len(fr) - 1, 0)
        yield v, c, l, len(fr) - 1, min(1.0, j / (0.8 * FPS))

def main():
    spec = json.load(open(sys.argv[1])); out = sys.argv[2]
    stills = sys.argv[sys.argv.index("--stills") + 1] if "--stills" in sys.argv else None
    keys = [s["key"] for s in spec["slices"]]
    assert 2 <= len(keys) <= 4, "house style: at most 4 slices"
    for f in spec["frames"]:
        tot = sum(f["values"][k] for k in keys)
        assert abs(tot - 100) < 0.6, f"{f['label']} sums to {tot}"
    first = spec["frames"][0]
    frames = list(timeline(spec))
    def draw(st):
        v, c, l, p, e = st
        return render_frame(spec, v, c["label"], c.get("centre_note", spec.get("centre_note", "")),
                            c.get("caption", ""), p, l, e, first["values"], first.get("tick", first["label"]))
    if stills:
        os.makedirs(stills, exist_ok=True)
        picks = [0, len(frames) // 3, 2 * len(frames) // 3, len(frames) - 1]
        for i in picks: draw(frames[i]).save(f"{stills}/f{i:04d}.png")
        print("stills:", picks); return
    tmp = out[:-4] + ".part.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                          "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    for st in frames: p.stdin.write(draw(st).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, out); print(out, f"{len(frames) / FPS:.1f}s")
    else:
        sys.exit("ffmpeg failed")

if __name__ == "__main__":
    main()
