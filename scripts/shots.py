"""Builds the site's screenshots, link previews, movie and metronome tick from AED Sim.

The captures are the app's own screens with no backdrop or caption, a folder per app
language. The site draws the phone around them in CSS and writes the captions as text.
"""

# cspell:ignore LANCZOS libx movflags atrim afade asetpts STARTPTS fflags bitexact -- Pillow's resampling filter and ffmpeg's options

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
# The movie's first 430 rows are the store's caption band, in English.
MOVIE_CROP = "886:1490:0:430"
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
    source = SOURCE / "en-US/preview.mp4"
    crop = f"crop={MOVIE_CROP}"
    quiet = ["ffmpeg", "-v", "error", "-y"]
    subprocess.run(
        [*quiet, "-i", source, "-vf", f"{crop},scale=708:-2", "-c:v", "libx264", "-crf", "24", "-preset", "slow"]
        + ["-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "96k", SITE / "static/rescue.mp4"],
        check=True,
    )
    subprocess.run(
        [*quiet, "-ss", POSTER_AT, "-i", source, "-frames:v", "1", "-vf", f"{crop},scale=708:-2", "-q:v", "3"]
        + [SITE / "static/rescue.jpg"],
        check=True,
    )


def tick():
    with tempfile.NamedTemporaryFile(suffix=".m4a") as sound:
        show = ["git", "-C", APP, "show", "origin/main:AEDSim/Resources/Sounds/metronome100.m4a"]
        subprocess.run(show, stdout=sound, check=True)
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", sound.name, "-af", TICK, "-ac", "1", "-c:a", "pcm_s16le"]
            + ["-fflags", "+bitexact", "-map_metadata", "-1", SITE / "static/metronome.wav"],
            check=True,
        )


def main():
    languages = site_languages()
    for language in languages:
        phone_shots(language)
        link_preview(language)
    movie()
    tick()
    print(f"{len(PHONE)} screenshots and a link preview in {len(languages)} languages, the movie and the tick")


main()
