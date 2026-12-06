#!/usr/bin/env python3
"""
Subtitle otomatis lokal - buat subtitle dari video dengan whisper.cpp.

Alur:
  1. ffmpeg mengekstrak audio 16 kHz mono dari video
  2. whisper.cpp mentranskripsi -> JSON
  3. JSON dikonversi ke SRT

Butuh: ffmpeg, whisper.cpp (binary `whisper-cli`/`main`), model .bin (mis. ggml-base.bin).
Tidak ada dependensi Python eksternal.

Contoh:
  python subtitle_gen.py film.mp4 --model ggml-base.bin
  python subtitle_gen.py film.mp4 --model ggml-base.bin --lang id
  python subtitle_gen.py --from-json hasil.json --out film.srt
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile


def srt_time(ms):
    """Milidetik -> 00:00:01,500"""
    ms = max(0, int(round(float(ms))))
    hours, ms = divmod(ms, 3600000)
    minutes, ms = divmod(ms, 60000)
    seconds, ms = divmod(ms, 1000)
    return '%02d:%02d:%02d,%03d' % (hours, minutes, seconds, ms)


def whisper_json_to_srt(data):
    """Konversi JSON whisper.cpp ke teks SRT."""
    segments = data.get('transcription')
    if segments is None:
        # dukung juga format daftar segmen langsung
        segments = data.get('segments') or []
    lines = []
    index = 1
    for seg in segments:
        text = (seg.get('text') or '').strip()
        if not text:
            continue
        offsets = seg.get('offsets') or {}
        start = offsets.get('from')
        end = offsets.get('to')
        if start is None or end is None:
            # fallback: parse timestamps "00:00:00,000"
            stamps = seg.get('timestamps') or {}
            start = parse_srt_time(stamps.get('from'))
            end = parse_srt_time(stamps.get('to'))
        if start is None or end is None:
            continue
        lines.append('%d' % index)
        lines.append('%s --> %s' % (srt_time(start), srt_time(end)))
        lines.append(text)
        lines.append('')
        index += 1
    return '\n'.join(lines)


def parse_srt_time(value):
    if not value:
        return None
    text = str(value).replace('.', ',')
    try:
        main, ms = text.split(',')
        h, m, s = main.split(':')
        return ((int(h) * 60 + int(m)) * 60 + int(s)) * 1000 + int(ms)
    except (ValueError, IndexError):
        return None


def find_whisper(explicit):
    if explicit:
        return explicit
    for name in ('whisper-cli.exe', 'whisper-cli', 'main.exe', 'main', 'whisper.exe'):
        path = shutil.which(name)
        if path:
            return path
    return ''


def convert_from_json(args):
    with open(args.from_json, 'r', encoding='utf-8-sig') as fh:
        data = json.load(fh)
    srt = whisper_json_to_srt(data)
    if not srt.strip():
        print('JSON tidak berisi segmen teks.', file=sys.stderr)
        return 1
    out = args.out or (os.path.splitext(args.from_json)[0] + '.srt')
    with open(out, 'w', encoding='utf-8') as fh:
        fh.write(srt)
    print('Subtitle ditulis:', out)
    return 0


def transcribe(args):
    ffmpeg = shutil.which(args.ffmpeg) if args.ffmpeg else shutil.which('ffmpeg')
    if not ffmpeg:
        print('ffmpeg tidak ditemukan. Pasang ffmpeg dulu (mis. winget install Gyan.FFmpeg).', file=sys.stderr)
        return 1

    whisper = find_whisper(args.whisper)
    if not whisper:
        print('whisper.cpp tidak ditemukan (whisper-cli / main). Lihat: https://github.com/ggml-org/whisper.cpp', file=sys.stderr)
        return 1

    if not args.model or not os.path.isfile(args.model):
        print('Model whisper tidak ditemukan: %s' % (args.model or '(belum diisi)'), file=sys.stderr)
        print('Unduh model ggml, mis. ggml-base.bin dari halaman release whisper.cpp.', file=sys.stderr)
        return 1

    if not os.path.isfile(args.video):
        print('Video tidak ditemukan:', args.video, file=sys.stderr)
        return 1

    workdir = tempfile.mkdtemp(prefix='subtitle_')
    wav = os.path.join(workdir, 'audio.wav')
    prefix = os.path.join(workdir, 'hasil')

    print('1/3 ekstrak audio…')
    cmd = [ffmpeg, '-y', '-i', args.video, '-ar', '16000', '-ac', '1', '-c:a', 'pcm_s16le', wav]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print('2/3 transkripsi dengan whisper.cpp…')
    cmd = [whisper, '-m', args.model, '-f', wav, '-oj', '-of', prefix]
    if args.lang:
        cmd += ['-l', args.lang]
    subprocess.run(cmd, check=True)

    json_path = prefix + '.json'
    if not os.path.isfile(json_path):
        print('whisper.cpp tidak menghasilkan JSON.', file=sys.stderr)
        return 1

    print('3/3 konversi ke SRT…')
    args.from_json = json_path
    args.out = args.out or (os.path.splitext(args.video)[0] + '.srt')
    result = convert_from_json(args)

    if not args.keep_wav:
        shutil.rmtree(workdir, ignore_errors=True)
    return result


def main():
    parser = argparse.ArgumentParser(description='Subtitle otomatis lokal (whisper.cpp)')
    parser.add_argument('video', nargs='?', help='file video/audio')
    parser.add_argument('--from-json', help='konversi JSON whisper.cpp yang sudah ada ke SRT')
    parser.add_argument('--model', default='', help='model whisper.cpp (mis. ggml-base.bin)')
    parser.add_argument('--lang', default='id', help='bahasa (default id)')
    parser.add_argument('--whisper', default='', help='path binary whisper.cpp')
    parser.add_argument('--ffmpeg', default='', help='path ffmpeg')
    parser.add_argument('--out', default='', help='file SRT keluaran')
    parser.add_argument('--keep-wav', action='store_true')
    args = parser.parse_args()

    if args.from_json:
        return convert_from_json(args)
    if not args.video:
        parser.error('butuh file video atau --from-json')
    return transcribe(args)


if __name__ == '__main__':
    sys.exit(main())
