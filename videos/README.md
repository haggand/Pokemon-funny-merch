# Critter sing-along videos

Python generator for the Meme Critter Mart short videos (vertical 1080x1920, 30 fps).
Everything is original: songs, lyrics and melodies are written here, music is synthesized
with numpy, voices come from the open-source Piper TTS voice "Amy", and the critters are the
shop's own SVG art from `site/assets/art`.

| Script | Video |
|---|---|
| `v1_nap_song.py` | The Nap Song (Blorbo) |
| `v2_peekaboo.py` | Peekaboo Critters (all six, surprise boxes) |
| `v3_floppy_flop.py` | Do the Floppy Flop (dance challenge) |
| `promo.py` | Five 15-18 s promo clips (`python3 videos/promo.py videos/out nap grumpus game fit drop`) |
| `promo_bold.py` | Three darker gamer/gym promo clips (needs the Piper "ryan" voice in videos/voices too) |

## Setup

```bash
sudo apt install ffmpeg            # or brew install ffmpeg
pip install numpy scipy pillow cairosvg piper-tts
mkdir -p videos/voices && cd videos/voices
curl -LO https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/amy/medium/en_US-amy-medium.onnx
curl -LO https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/amy/medium/en_US-amy-medium.onnx.json
```

## Render

```bash
python3 videos/v1_nap_song.py videos/out            # full video (~30-50 s on 4 cores)
python3 videos/v1_nap_song.py videos/out --still    # a few PNG stills for checking layout
```

Each video ends with a merch moment labelled "Ad" that talks to grown-ups, then the shop end card.
Keep that label if you edit them. Font: Lilita One (SIL Open Font License, see `fonts/OFL.txt`).
