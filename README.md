# Local Auto Subtitles

[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)](#requirements)
[![Python](https://img.shields.io/badge/python-3.9%2B-blue)](#requirements)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Generate subtitles (SRT) from video with [whisper.cpp](https://github.com/ggml-org/whisper.cpp) -
fully local, no cloud.

## Requirements

- `ffmpeg` (audio extraction) - `winget install Gyan.FFmpeg` on Windows
- whisper.cpp binary (`whisper-cli` / `main`) and a model (e.g. `ggml-base.bin`)
- Python 3.9+ (standard library only)

## Usage

```powershell
# directly from a video
python subtitle_gen.py film.mp4 --model ggml-base.bin

# Indonesian (default), or another language
python subtitle_gen.py film.mp4 --model ggml-base.bin --lang id

# convert an existing whisper JSON (no ffmpeg/whisper needed)
python subtitle_gen.py --from-json hasil.json --out film.srt
```

Output: `film.srt` next to the video.

### Options

| Option | Meaning |
| --- | --- |
| `--model` | whisper.cpp model file (e.g. `ggml-base.bin`) |
| `--lang` | language (default `id`) |
| `--whisper` | path to the whisper.cpp binary |
| `--ffmpeg` | path to ffmpeg |
| `--out` | output SRT file |
| `--keep-wav` | keep the extracted WAV file |

## How it works

1. ffmpeg → 16 kHz mono WAV audio
2. whisper.cpp → transcription JSON
3. JSON → SRT (`whisper_json_to_srt`)

## Tested

- JSON → SRT converter with millisecond offsets, including segments without offsets
  (fallback to `00:00:00,000` timestamps) - the SRT output is exact.
- Clear error messages when ffmpeg/whisper/model are missing.

## Tests

The pure conversion functions are covered by pytest:

```powershell
pip install pytest
python -m pytest -q
```

## Limitations

- The full transcription path has not been tested because whisper.cpp and a model are not
  installed on this machine.
- Accuracy depends on the whisper model (base/small are better but heavier).

## License

MIT - see [LICENSE](LICENSE).
