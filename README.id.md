# Subtitle Otomatis Lokal

[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)](#kebutuhan)
[![Python](https://img.shields.io/badge/python-3.9%2B-blue)](#kebutuhan)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Membuat subtitle (SRT) dari video menggunakan [whisper.cpp](https://github.com/ggml-org/whisper.cpp) -
sepenuhnya lokal, tanpa cloud.

## Kebutuhan

- `ffmpeg` (ekstrak audio) - `winget install Gyan.FFmpeg` di Windows
- binary whisper.cpp (`whisper-cli` / `main`) dan model (mis. `ggml-base.bin`)
  - folder `tools/` di-ignore git, jadi binary dan model lokal bisa ditaruh di sana
- Python 3.9+ (hanya standard library)

## Pakai

```powershell
# dari video langsung
python subtitle_gen.py film.mp4 --model ggml-base.bin

# bahasa Indonesia (default), atau lain
python subtitle_gen.py film.mp4 --model ggml-base.bin --lang id

# konversi JSON whisper yang sudah ada (tanpa ffmpeg/whisper)
python subtitle_gen.py --from-json hasil.json --out film.srt
```

Hasil: `film.srt` di samping video.

### Opsi

| Opsi | Arti |
| --- | --- |
| `--model` | file model whisper.cpp (mis. `ggml-base.bin`) |
| `--lang` | bahasa (default `id`) |
| `--whisper` | path binary whisper.cpp |
| `--ffmpeg` | path ffmpeg |
| `--out` | file SRT keluaran |
| `--keep-wav` | simpan file WAV hasil ekstrak |

## Cara kerja

1. ffmpeg → audio 16 kHz mono WAV
2. whisper.cpp → JSON transkripsi
3. JSON → SRT (`whisper_json_to_srt`)

## Sudah diuji

- Konverter JSON → SRT dengan offset milidetik, termasuk segmen tanpa offset
  (fallback ke timestamp `00:00:00,000`) - hasil SRT tepat.
- Pesan error jelas saat ffmpeg/whisper/model tidak ada.

## Tes

Fungsi konversi murni diuji dengan pytest:

```powershell
pip install pytest
python -m pytest -q
```

## Batasan

- Jalur transkripsi penuh belum diuji karena whisper.cpp & model belum terpasang di mesin ini.
- Akurasi tergantung model whisper (base/small lebih baik, lebih berat).

## Lisensi

MIT - lihat [LICENSE](LICENSE).
