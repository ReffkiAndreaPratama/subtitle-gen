# Subtitle Otomatis Lokal

Membuat subtitle (SRT) dari video menggunakan [whisper.cpp](https://github.com/ggml-org/whisper.cpp) -
sepenuhnya lokal, tanpa cloud.

## Butuh

- `ffmpeg` (ekstrak audio) - `winget install Gyan.FFmpeg`
- binary whisper.cpp (`whisper-cli` / `main`) dan model (mis. `ggml-base.bin`)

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

## Cara kerja

1. ffmpeg → audio 16 kHz mono WAV
2. whisper.cpp → JSON transkripsi
3. JSON → SRT (`whisper_json_to_srt`)

## Sudah diuji

- Konverter JSON → SRT dengan offset milidetik, termasuk segmen tanpa offset
  (fallback ke timestamp `00:00:00,000`) - hasil SRT tepat.
- Pesan error jelas saat ffmpeg/whisper/model tidak ada.

## Batasan

- Jalur transkripsi penuh belum diuji karena whisper.cpp & model belum terpasang di mesin ini.
- Akurasi tergantung model whisper (base/small lebih baik, lebih berat).
