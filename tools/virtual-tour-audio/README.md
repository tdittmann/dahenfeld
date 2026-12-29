# Virtual tour audio

Generates one MP3 per station of the virtual tour. The speech is created locally and free of
charge with [Piper](https://github.com/OHF-Voice/piper1-gpl) and the German voice "Thorsten" (CC0).

## Installation

Requires `ffmpeg` and Python 3.12 (Piper could not be installed with Python 3.15).

```
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m piper_tts.download_voices --download-dir voices de_DE-thorsten-high
```

## Execution

The texts are loaded from the backend, using the credentials of `/.env`.

```
python generate.py          # all stations, unchanged texts are skipped
python generate.py 2 5      # only these stations
python generate.py --text   # only print the spoken text
python -m unittest          # tests
```

The files are written to `output/station-XX.mp3`. Upload them to the backend and enter the URL in
the field `audio` of the station. Words which are pronounced wrongly can be corrected in
`REPLACEMENTS` in `speech_text.py`.
