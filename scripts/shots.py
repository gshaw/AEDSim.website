"""Builds the site's screenshots, link previews, movies and metronome tick from AED Sim.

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
RESCUES = SOURCE / "raw/rescues"
APP = Path(os.environ.get("AEDSIM_REPO", Path.home() / "Developer/AEDSim"))
PHONE = ["shock", "cpr", "remote", "aed", "foreign", "manual", "automatic", "timer"]
WIDTH = 660
# The band of the iPad's screen that holds the AED's name, display and keys, at 1200 x 630.
OG_BOX = (0, 800, 2064, 1884)
# English is the movie Gerry approved for the store, cut by hand before movie.sh found the cuts:
# the recording's frames, the band's height and the poster's second.
ENGLISH_CUTS = [(69, 195), (246, 336), (494, 599), (746, 798), (1008, 1110), (1149, 1182), (1182, 1514)]
ENGLISH = (SOURCE / "en-US/preview.mp4", ENGLISH_CUTS, 430, 15)
# The store's locale where it isn't the app's own code for the language.
STORE = {"de": "de-DE", "es": "es-ES", "fr": "fr-FR", "nl": "nl-NL", "nb": "no"}
# The store's movie is 886 wide, less the recording's top 112 rows and with a caption band above.
SAME_ROWS = "[0:v]scale=886:-2,crop=886:{rows}:0:112[site];[1:v]crop=886:{rows}:0:{band}[store];[site][store]psnr=stats_file=-"
# Cut alike, every frame scores 35. Three frames out, the worst scores 27.
MATCH = 32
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


# The app's movie.sh finds each language's cuts and lays its voice and sounds under them. It
# prints the poster's time code, and only its trace has the cuts and the band's height.
def store_movies(languages, work):
    archive = subprocess.run(["git", "-C", APP, "archive", "origin/main", "AEDSim", "AppStore/media"], capture_output=True, check=True)
    subprocess.run(["tar", "x", "-C", work], input=archive.stdout, check=True)
    locales = {language: STORE.get(language, capture_folder(language).name) for language in languages}
    command = ["zsh", "-x", work / "AppStore/media/movie.sh", RESCUES, work / "store", *locales.values()]
    run = subprocess.run(command, capture_output=True, text=True)
    if run.returncode:
        sys.exit(f"movie.sh failed:\n{run.stderr[-2000:]}")
    movies = {}
    for language, locale in locales.items():
        store = work / "store" / locale / "preview.mp4"
        trace = next(line for line in run.stderr.splitlines() if "> ffmpeg " in line and line.endswith(str(store)))
        cuts = re.findall(r"trim=start_frame=(\d+):end_frame=(\d+)", trace)
        band = int(re.search(r"scale=886:(\d+):flags=neighbor", trace)[1])
        seconds, frames = re.search(rf"^{locale} .* poster 00:00:(\d+):(\d+)$", run.stdout, re.M).groups()
        movies[language] = (store, cuts, band, int(seconds) + int(frames) / 30)
    return movies


def movie(language, store, cuts, band, poster_at):
    folder = SITE / "static/screenshots" / language
    out = folder / "rescue.mp4"
    recording = RESCUES / f"{capture_folder(language).name}.mp4"
    quiet = ["ffmpeg", "-v", "error", "-y"]
    graph = f"[0:v]fps=30,scale={WIDTH}:-2:flags=lanczos,split={len(cuts)}" + "".join(f"[s{i}]" for i in range(len(cuts))) + ";"
    graph += "".join(f"[s{i}]trim=start_frame={start}:end_frame={end},setpts=PTS-STARTPTS[c{i}];" for i, (start, end) in enumerate(cuts))
    graph += "".join(f"[c{i}]" for i in range(len(cuts))) + f"concat=n={len(cuts)},fps=30[v]"
    subprocess.run(
        [*quiet, "-i", recording, "-i", store, "-filter_complex", graph, "-map", "[v]", "-map", "1:a"]
        + ["-c:v", "libx264", "-crf", "24", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
        + ["-c:a", "aac", "-b:a", "96k", "-shortest", out],
        check=True,
    )
    frame = [*quiet, "-ss", f"{poster_at:.3f}", "-i", out, "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"]
    poster = Image.open(io.BytesIO(subprocess.run(frame, capture_output=True, check=True).stdout))
    # ffmpeg's own JPEG has a duller orange than the movie it comes from.
    poster.convert("RGB").save(folder / "rescue.jpg", "JPEG", quality=88, optimize=True)
    compare = ["ffmpeg", "-v", "error", "-i", out, "-i", store, "-lavfi", SAME_ROWS.format(rows=1920 - band, band=band), "-f", "null", "-"]
    scores = re.findall(r"psnr_avg:([\d.]+)", subprocess.run(compare, capture_output=True, text=True, check=True).stdout)
    frames = sum(int(end) - int(start) for start, end in cuts)
    if len(scores) != frames or min(map(float, scores)) < MATCH:
        sys.exit(f"The {language} movie is not cut as the store's")
    return frames / 30, min(map(float, scores))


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
    with tempfile.TemporaryDirectory() as work:
        others = [language for language in languages if language != "en"]
        for language, made in {"en": ENGLISH, **store_movies(others, Path(work))}.items():
            seconds, score = movie(language, *made)
            print(f"{language}: a movie of {seconds:.1f} s, its worst frame scoring {score:.1f}")
    tick()
    print(f"{len(PHONE)} screenshots, a movie and a link preview in {len(languages)} languages, and the tick")


main()
