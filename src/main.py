
import os
import json
import re
import subprocess
import textwrap
from datetime import datetime, timezone
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)

WIDTH, HEIGHT = 1080, 1920


def env(name, default=None, required=False):
    value = os.getenv(name) or default
    if required and not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def gemini_script():
    api_key = env("GEMINI_API_KEY", required=True)
    model = env("GEMINI_MODEL", "gemini-3.5-flash-lite")

    topics = [
        x.strip()
        for x in (ROOT / "topics.txt").read_text().splitlines()
        if x.strip()
    ]

    day = datetime.now().strftime("%Y-%m-%d")

    prompt = f"""
Create one original Instagram Reel for the thoughtful self-growth
brand Casually Complex.

Today's date: {day}.
Topic pool: {", ".join(topics)}.

Choose ONE topic. Make the Reel 25-35 seconds spoken aloud,
emotionally intelligent, specific, memorable, non-cliché, and useful.

Do not make medical claims or pretend psychology opinions are scientific facts.
Avoid generic hustle culture and fake quotes.

Return ONLY valid JSON with keys:
hook (max 9 words),
narration (75-95 words),
caption (max 450 characters),
hashtags (array of 5-8 strings),
visual_keyword (2-3 words).

Narration must sound natural when read aloud.
End with a reflective question or one small action.
Do not include stage directions.
"""

    url = (
        "https://generativelanguage.googleapis.com/"
        f"v1beta/models/{model}:generateContent"
    )

    response = requests.post(
        url,
        params={"key": api_key},
        json={
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "responseMimeType": "application/json",
                "temperature": 0.85
            }
        },
        timeout=60
    )

    response.raise_for_status()

    payload = response.json()
    raw = payload["candidates"][0]["content"]["parts"][0]["text"]
    data = json.loads(raw)

    for key in ("hook", "narration", "caption", "hashtags"):
        if key not in data:
            raise ValueError(f"Gemini response missing {key}")

    if not isinstance(data["hashtags"], list):
        data["hashtags"] = []

    return data


def font_path(bold=False):
    candidates = [
        (
            "/usr/share/fonts/truetype/dejavu/"
            "DejaVuSerif-Bold.ttf"
            if bold else
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
        ),
        (
            "/usr/share/fonts/truetype/liberation2/"
            "LiberationSerif-Bold.ttf"
            if bold else
            "/usr/share/fonts/truetype/liberation2/"
            "LiberationSerif-Regular.ttf"
        )
    ]

    for path in candidates:
        if Path(path).exists():
            return path

    return None


def make_cover(hook):
    img = Image.new("RGB", (WIDTH, HEIGHT), "#EDE5D8")
    px = img.load()

    for y in range(HEIGHT):
        shade = int(8 * y / HEIGHT)

        for x in range(WIDTH):
            px[x, y] = (
                237 - shade,
                229 - shade,
                216 - shade
            )

    draw = ImageDraw.Draw(img)

    serif_path = font_path(True)
    regular_path = font_path(False)

    serif = (
        ImageFont.truetype(serif_path, 94)
        if serif_path else ImageFont.load_default()
    )

    small = (
        ImageFont.truetype(regular_path, 30)
        if regular_path else ImageFont.load_default()
    )

    draw.text(
        (92, 120),
        "CASUALLY COMPLEX",
        fill="#6B5546",
        font=small
    )

    draw.line(
        (92, 185, 988, 185),
        fill="#B9A895",
        width=2
    )

    words = textwrap.wrap(hook.upper(), width=17)

    if len(words) > 5:
        words = words[:4] + [" ".join(words[4:])]

    y = 600

    for line in words:
        draw.text(
            (92, y),
            line,
            fill="#30251F",
            font=serif
        )
        y += 125

    draw.line(
        (92, 1450, 988, 1450),
        fill="#B9A895",
        width=2
    )

    draw.text(
        (92, 1500),
        "A LITTLE MORE CLARITY, EVERY DAY.",
        fill="#6B5546",
        font=small
    )

    draw.text(
        (92, 1770),
        "@CASUALLY.COMPLEX",
        fill="#6B5546",
        font=small
    )

    path = OUT / "cover.png"
    img.save(path)

    return path



    
           
def render_reel(data):
    import base64

    cover = make_cover(data["hook"])
    audio = OUT / "voice.mp3"
    video = OUT / "reel.mp4"

    api_key = env("GEMINI_API_KEY", required=True)

    tts_model = env("GEMINI_TTS_MODEL", "gemini-2.5-flash-preview-tts")

    url = (
        "https://generativelanguage.googleapis.com/"
        f"v1beta/models/{tts_model}:generateContent"
    )

    response = requests.post(
        url,
        params={"key": api_key},
        json={
            "contents": [{
                "parts": [{
                    "text": data["narration"]
                }]
            }],
            "generationConfig": {
                "responseModalities": ["AUDIO"],
                "speechConfig": {
                    "voiceConfig": {
                        "prebuiltVoiceConfig": {
                            "voiceName": "Aoede"
                        }
                    }
                }
            }
        },
        timeout=120
    )

    response.raise_for_status()

    result = response.json()
    audio_data = result["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]

    pcm = base64.b64decode(audio_data)

    wav = OUT / "voice.wav"

    import wave

    with wave.open(str(wav), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(24000)
        f.writeframes(pcm)

    subprocess.run(
        [
            "ffmpeg", "-y",
            "-loop", "1",
            "-framerate", "30",
            "-i", str(cover),
            "-i", str(wav),
            "-vf",
            "zoompan=z='min(zoom+0.00035,1.06)':"
            "d=1:s=1080x1920:fps=30,format=yuv420p",
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-c:a", "aac",
            "-b:a", "128k",
            "-shortest",
            "-movflags", "+faststart",
            str(video)
        ],
        check=True
    )

    return video



def main():
    data = gemini_script()

    tags = " ".join(
        "#" + re.sub(
            r"[^A-Za-z0-9_]",
            "",
            str(tag)
        ).lstrip("#")
        for tag in data["hashtags"]
    )

    caption = (
        f'{data["caption"]}\n\n'
        f'{tags}\n\n'
        'Visuals: original typography animation.'
    )

    video = render_reel(data)

    day = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    archive = ROOT / "public" / "reels" / f"{day}.mp4"
    archive.parent.mkdir(parents=True, exist_ok=True)
    archive.write_bytes(video.read_bytes())

    repo_full = env("GITHUB_REPOSITORY", required=True)
    repo = repo_full.split("/", 1)[1]

    branch = env("GITHUB_REF_NAME", "main")

    video_url = (
        f"https://raw.githubusercontent.com/"
        f"{repo_full}/{branch}/public/reels/{day}.mp4"
    )

    record = {
        "date_utc": day,
        "hook": data["hook"],
        "narration": data["narration"],
        "caption": caption,
        "video_url": video_url
    }

    (OUT / f"{day}.json").write_text(
        json.dumps(record, indent=2)
    )

    print(json.dumps({
        "message": "Reel generated",
        "video_url": video_url,
        "hook": data["hook"]
    }))

    print("Generation complete.")


if __name__ == "__main__":
    main()
