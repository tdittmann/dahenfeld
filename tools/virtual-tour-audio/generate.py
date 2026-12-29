"""Generates one MP3 per virtual tour station with the free Piper voice "Thorsten"."""

import argparse
import base64
import hashlib
import json
import subprocess
import urllib.request
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from piper_tts import PiperVoice, SynthesisConfig

from speech_text import paragraphs

HERE = Path(__file__).parent
ENV_FILE = HERE.parent.parent / ".env"
VOICE = HERE / "voices" / "de_DE-thorsten-high.onnx"
OUTPUT = HERE / "output"
LENGTH_SCALE = 1.08  # > 1 speaks slower
SENTENCE_PAUSE = 0.35
PARAGRAPH_PAUSE = 0.8
WORKERS = 4


def read_env() -> dict[str, str]:
    env = {}
    for line in ENV_FILE.read_text().splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            env[key.strip()] = value.strip().strip("\"'")
    return env


def load_stations() -> list[dict]:
    env = read_env()
    login = f"{env['VITE_BACKEND_AUTH_USER']}:{env['VITE_BACKEND_AUTH_PASSWORD']}"
    request = urllib.request.Request(
        env["VITE_BACKEND_URL"] + "/virtual-tour.php",
        headers={"Authorization": "Basic " + base64.b64encode(login.encode()).decode()},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def generate(station: dict, texts: list[str]) -> str:
    name = f"station-{int(station['id']):02d}"
    target = OUTPUT / f"{name}.mp3"
    hash_file = OUTPUT / f"{name}.hash"
    settings = [VOICE.name, LENGTH_SCALE, SENTENCE_PAUSE, PARAGRAPH_PAUSE]
    digest = hashlib.sha256(json.dumps([settings, texts]).encode()).hexdigest()
    if target.exists() and hash_file.exists() and hash_file.read_text() == digest:
        return f"{name}: unchanged"

    voice = PiperVoice.load(VOICE)
    rate = voice.config.sample_rate
    config = SynthesisConfig(length_scale=LENGTH_SCALE)
    pcm = bytearray()
    for text in texts:
        for chunk in voice.synthesize(text, config):
            pcm += chunk.audio_int16_bytes + bytes(2 * int(rate * SENTENCE_PAUSE))
        pcm += bytes(2 * int(rate * (PARAGRAPH_PAUSE - SENTENCE_PAUSE)))

    temporary = target.with_suffix(".part")
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(rate), "-ac", "1", "-i", "-",
         "-af", "loudnorm=I=-16:TP=-1.5", "-ar", "44100", "-b:a", "64k",
         "-metadata", f"title={station['title'].strip()}", "-f", "mp3", str(temporary)],
        input=bytes(pcm), check=True,
    )
    temporary.replace(target)
    hash_file.write_text(digest)
    return f"{name}: {len(pcm) / 2 / rate / 60:.1f} min, {sum(map(len, texts))} characters"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ids", nargs="*", type=int, help="only these stations (default: all)")
    parser.add_argument("--text", action="store_true", help="only print the spoken text")
    args = parser.parse_args()

    stations = [s for s in load_stations() if not args.ids or int(s["id"]) in args.ids]
    texts = [paragraphs(s["description"]) for s in stations]
    if args.text:
        for station, text in zip(stations, texts):
            print(f"\n## {station['id']} {station['title']}\n" + "\n".join(text))
        return

    OUTPUT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(WORKERS) as pool:
        for result in pool.map(generate, stations, texts):
            print(result, flush=True)


if __name__ == "__main__":
    main()
