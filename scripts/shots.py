"""Builds the site's screenshots, link previews, movie and metronome tick from AED Sim.

The captures are the app's own screens with no backdrop or caption, a folder per app
language. The site draws the phone around them in CSS and writes the captions as text.
"""

# cspell:ignore LANCZOS libx movflags atrim afade asetpts STARTPTS fflags bitexact setpts psnr lavfi -- Pillow's resampling filter and ffmpeg's options

import io
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

SITE = Path(__file__).resolve().parent.parent
SOURCE = Path(os.environ.get("AEDSIM_SHOTS", Path.home() / "Developer/AEDSim.screenshots/4.0"))
CAPTURES = SOURCE / "raw/captures"
APP = Path(os.environ.get("AEDSIM_REPO", Path.home() / "Developer/AEDSim"))
PHONE = ["shock", "cpr", "remote", "aed", "foreign", "manual", "automatic", "timer"]
WIDTH = 660
# The band of the iPad's screen that holds the AED's name, display and keys, at 1200 x 630.
OG_BOX = (0, 800, 2064, 1884)
# The store's movie is the recorded rescue cut at these times, 886 wide, less its top 112
# rows and with a caption band over its first 430. The times are movie.sh's in the AEDSim
# repo, measured on this recording.
MOVIE_CUTS = [(2.30, 6.50), (8.20, 11.20), (16.45, 19.95), (24.85, 26.60), (33.60, 37.00), (38.30, 39.40), (39.40, 50.45)]
SAME_ROWS = "[0:v]scale=886:-2,crop=886:1490:0:112[site];[1:v]crop=886:1490:0:430[store];[site][store]psnr=stats_file=-"
# Cut alike, every frame scores 35. Three frames out, the worst scores 27.
MATCH = 32
POSTER_AT = "15"
# The app's 100 BPM recording has a tick every 26,460 samples. Its third starts at this
# sample and is silent 240 ms later.
TICK = "atrim=start_sample=56203:end_sample=66787,asetpts=PTS-STARTPTS,afade=t=out:st=0.23:d=0.01"


def site_languages():
    text = (SITE / "hugo.toml").read_text()
    return re.findall(r"^\[languages\.([a-z-]+)\]$", text, re.M)


def capture_folder(language):
    for folder in CAPTURES.iterdir():
        if folder.name.lower() == language:
            return folder
    sys.exit(f"No captures for {language} in {CAPTURES}")


def island_box(image):
    top = image.crop((0, 0, image.width, image.height // 12)).convert("RGB")
    black = top.point(lambda value: 255 if value == 0 else 0).convert("L")
    box = black.getbbox()
    if box is None:
        sys.exit("No Dynamic Island found in the shock capture")
    return box


# A simulator's screenshot comes with or without the Dynamic Island, frame by frame. The
# store's tool draws it where it is missing, so this does too.
def has_island(image, box):
    left, top, right, bottom = box
    return image.getpixel(((left + right) // 2, (top + bottom) // 2)) == (0, 0, 0)


def draw_island(image, box):
    scale = 4
    mask = Image.new("L", (image.width * scale, image.height * scale), 0)
    left, top, right, bottom = (edge * scale for edge in box)
    ImageDraw.Draw(mask).rounded_rectangle((left, top, right, bottom), radius=(bottom - top) / 2, fill=255)
    image.paste((0, 0, 0), mask=mask.resize(image.size, Image.LANCZOS))


def phone_shots(language):
    folder = capture_folder(language) / "iphone-6.9"
    out = SITE / "static/screenshots" / language
    out.mkdir(parents=True, exist_ok=True)
    box = island_box(Image.open(folder / "shock.png"))
    for name in PHONE:
        image = Image.open(folder / f"{name}.png").convert("RGB")
        if not has_island(image, box):
            draw_island(image, box)
        height = round(image.height * WIDTH / image.width)
        image.resize((WIDTH, height), Image.LANCZOS).save(out / f"{name}.webp", "WEBP", quality=90, method=6)


def link_preview(language):
    image = Image.open(capture_folder(language) / "ipad-13/shock.png").convert("RGB")
    name = "og.jpg" if language == "en" else f"og.{language}.jpg"
    image.crop(OG_BOX).resize((1200, 630), Image.LANCZOS).save(SITE / "static" / name, "JPEG", quality=88, optimize=True)


def movie():
    recording = SOURCE / "raw/rescues/en.mp4"
    store = SOURCE / "en-US/preview.mp4"
    out = SITE / "static/rescue.mp4"
    quiet = ["ffmpeg", "-v", "error", "-y"]
    cuts = range(len(MOVIE_CUTS))
    graph = f"[0:v]fps=30,scale={WIDTH}:-2:flags=lanczos,split={len(MOVIE_CUTS)}" + "".join(f"[s{i}]" for i in cuts) + ";"
    graph += "".join(f"[s{i}]trim={start}:{end},setpts=PTS-STARTPTS[c{i}];" for i, (start, end) in enumerate(MOVIE_CUTS))
    graph += "".join(f"[c{i}]" for i in cuts) + f"concat=n={len(MOVIE_CUTS)},fps=30[v]"
    subprocess.run(
        [*quiet, "-i", recording, "-i", store, "-filter_complex", graph, "-map", "[v]", "-map", "1:a"]
        + ["-c:v", "libx264", "-crf", "24", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
        + ["-c:a", "aac", "-b:a", "96k", "-shortest", out],
        check=True,
    )
    frame = [*quiet, "-ss", POSTER_AT, "-i", out, "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"]
    poster = Image.open(io.BytesIO(subprocess.run(frame, capture_output=True, check=True).stdout))
    # ffmpeg's own JPEG has a duller orange than the movie it comes from.
    poster.convert("RGB").save(SITE / "static/rescue.jpg", "JPEG", quality=88, optimize=True)
    compare = ["ffmpeg", "-v", "error", "-i", out, "-i", store, "-lavfi", SAME_ROWS, "-f", "null", "-"]
    scores = re.findall(r"psnr_avg:([\d.]+)", subprocess.run(compare, capture_output=True, text=True, check=True).stdout)
    if not scores or min(map(float, scores)) < MATCH:
        sys.exit("The movie is not cut as the store's: measure MOVIE_CUTS again")


def tick():
    with tempfile.NamedTemporaryFile(suffix=".m4a") as sound:
        show = ["git", "-C", APP, "show", "origin/main:AEDSim/Resources/Sounds/metronome100.m4a"]
        subprocess.run(show, stdout=sound, check=True)
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", sound.name, "-af", TICK, "-ac", "1", "-c:a", "pcm_s16le"]
            + ["-fflags", "+bitexact", "-map_metadata", "-1", SITE / "static/metronome.wav"],
            check=True,
        )
    # site.js writes its two minutes of ticks under this file's header, and takes it to be 44 bytes.
    if (SITE / "static/metronome.wav").read_bytes()[36:40] != b"data":
        sys.exit("metronome.wav's header is not the plain 44 bytes site.js expects")


def main():
    languages = site_languages()
    for language in languages:
        phone_shots(language)
        link_preview(language)
    movie()
    tick()
    print(f"{len(PHONE)} screenshots and a link preview in {len(languages)} languages, the movie and the tick")


main()
