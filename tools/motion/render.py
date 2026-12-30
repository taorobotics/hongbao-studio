"""Render a three-second loop. Requires Playwright, Chrome, FFmpeg and ffprobe."""
import argparse
import base64
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MOVIES = ROOT / "skills/hongbao-studio/assets/motion"
EXAMPLES = ROOT / "examples"
SCENES = ("gilt", "moon", "persimmon")
FPS = 24
FRAMES = 3 * FPS


def verify(path):
    result = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-show_packets",
        "-count_frames", "-of", "json", path])
    info = json.loads(result)
    stream, = info["streams"]
    meta = info["format"]
    required = {"codec_type": "video", "codec_name": "h264", "pix_fmt": "yuv420p",
                "width": 960, "height": 1280, "avg_frame_rate": "24/1",
                "nb_read_frames": str(FRAMES), "sample_aspect_ratio": "1:1"}
    for key, expected in required.items():
        if stream.get(key) != expected:
            raise ValueError(f"{path.name}: expected {key}={expected}, got {stream.get(key)}")
    sizes = [int(p["size"]) for p in info["packets"]]
    peak = max(sum(sizes[i:i+FPS]) for i in range(len(sizes)-FPS+1)) * 8
    if ("mp4" not in meta["format_name"] or float(meta["duration"]) != 3 or
            int(meta["size"]) > 20_000_000 or max(peak, int(meta["bit_rate"])) > 3_000_000):
        raise ValueError(f"{path.name}: check container, seconds, bytes and bitrate {meta}, peak={peak}")
    # Decode the entire movie and compare successive luma frames, including the loop seam.
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-xerror", "-i", path,
                                   "-vf", "scale=180:240,format=gray", "-f", "rawvideo", "-"])
    n = 180 * 240
    frames = [raw[i:i+n] for i in range(0, len(raw), n)]
    changes = [sum(abs(x-y) for x,y in zip(a,b)) for a,b in zip(frames, frames[1:]+frames[:1])]
    if len(frames) != FRAMES or len(set(frames)) != FRAMES or changes[-1] > 2 * max(changes[:-1]):
        raise ValueError(f"{path.name}: check frozen frames or a jump at the loop seam")
    print(f"{path.name}: {meta['size']} B, {int(meta['bit_rate'])/1000:.1f} kbit/s, "
          f"peak 1s {peak/1000:.1f}, loop delta {changes[-1]/n:.3f} vs max {max(changes)/n:.3f}")


def render(browser, scene, art, movie, preview):
    page = browser.new_page(offline=True)
    page.set_content('<canvas width="960" height="1280"></canvas>')
    page.add_script_tag(path=HERE / f"{scene}.js")
    mime = {".jpg": "jpeg", ".jpeg": "jpeg", ".png": "png"}[art.suffix.lower()]
    uri = "data:image/" + mime + ";base64," + base64.b64encode(art.read_bytes()).decode()
    page.evaluate("""async ([uri, func]) => {
        const base = document.createElement('canvas')
        const screen = document.querySelector('canvas')
        base.width = screen.width
        base.height = screen.height
        const img = new Image()
        img.src = uri
        await img.decode()
        const b = base.getContext('2d', {alpha:false})
        const k = Math.max(base.width / img.width, base.height / img.height)
        const w = img.width*k, h = img.height*k
        b.imageSmoothingQuality = 'high'
        b.drawImage(img, (base.width-w)/2, (base.height-h)/2, w,h)
        const g = screen.getContext('2d', {alpha:false})
        const draw = window[func](screen, base)
        window.paintFrame = t => {
            g.drawImage(base, 0, 0)
            g.save()
            draw(t)
            g.restore()
            return screen.toDataURL('image/png').split(',')[1]
        }
    }""", [uri, "make" + scene.capitalize()])
    with tempfile.TemporaryDirectory(prefix="hongbao-") as tmp:
        mp4 = Path(tmp) / f"{scene}.mp4"
        gif = Path(tmp) / f"{scene}.gif"
        cmd = ["ffmpeg", "-v", "error", "-f", "image2pipe", "-framerate", str(FPS),
               "-vcodec", "png", "-i", "pipe:0", "-an", "-vf",
               "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1",
               "-color_primaries", "bt709", "-colorspace", "bt709", "-color_trc", "bt709",
               "-c:v", "libx264", "-preset", "slow", "-crf", "17",
               "-maxrate", "2320k", "-bufsize", "1700k", "-g", str(FRAMES),
               "-sc_threshold", "0", "-movflags", "+faststart", mp4]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
            for i in range(FRAMES):
                proc.stdin.write(base64.b64decode(page.evaluate("t => paintFrame(t)", i/FRAMES)))
                if (i+1) % FPS == 0:
                    print(scene, i+1, "/", FRAMES, flush=True)
        page.close()
        if proc.returncode:
            raise subprocess.CalledProcessError(proc.returncode, cmd)
        verify(mp4)
        subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-filter_complex",
                        "[0:v]fps=10,scale=270:360:flags=lanczos,split[a][b];"
                        "[a]palettegen=stats_mode=full[p];"
                        "[b][p]paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle",
                        "-loop", "0", gif], check=True)
        movie.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(mp4, movie)
        shutil.copyfile(gif, preview)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scene", choices=SCENES)
    parser.add_argument("--art", type=Path, help="Custom background. Use with --scene and --out-dir.")
    parser.add_argument("--out-dir", type=Path, help="Write new files here instead of updating the examples.")
    parser.add_argument("--check", action="store_true", help="Validate existing MP4 files only.")
    args = parser.parse_args()
    if args.art and (args.check or not args.out_dir or not args.scene or
                     args.art.suffix.lower() not in (".jpg", ".png", ".jpeg")):
        parser.error("Use --scene NAME --art FILE.jpg --out-dir DIR to make a custom loop.")
    tasks = []
    for scene in ([args.scene] if args.scene else SCENES):
        movie = (args.out_dir or MOVIES) / f"{scene}.mp4"
        gif = (args.out_dir or MOVIES) / f"{scene}-preview.gif"
        if args.check:
            verify(movie)
        elif args.out_dir and (movie.exists() or gif.exists()):
            parser.error(f"{scene}: please choose an unused output folder")
        else:
            tasks.append((scene, args.art or EXAMPLES / f"{scene}-cover.jpg", movie, gif))
    if tasks:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome")
            try:
                for task in tasks:
                    render(browser, *task)
            finally:
                browser.close()


if __name__ == "__main__":
    main()
