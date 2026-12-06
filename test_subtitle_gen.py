import json

import subtitle_gen


def test_srt_time():
    assert subtitle_gen.srt_time(0) == "00:00:00,000"
    assert subtitle_gen.srt_time(1500) == "00:00:01,500"
    assert subtitle_gen.srt_time(3661001) == "01:01:01,001"
    assert subtitle_gen.srt_time(-5) == "00:00:00,000"
    assert subtitle_gen.srt_time(999.6) == "00:00:01,000"


def test_parse_srt_time():
    assert subtitle_gen.parse_srt_time("00:00:01,500") == 1500
    assert subtitle_gen.parse_srt_time("00:00:01.500") == 1500
    assert subtitle_gen.parse_srt_time("01:02:03,004") == 3723004
    assert subtitle_gen.parse_srt_time("bukan waktu") is None
    assert subtitle_gen.parse_srt_time("") is None
    assert subtitle_gen.parse_srt_time(None) is None


def test_whisper_json_to_srt_with_offsets():
    data = {
        "transcription": [
            {"text": " Halo dunia ", "offsets": {"from": 0, "to": 1500}},
            {"text": "", "offsets": {"from": 1500, "to": 2000}},
            {"text": "Baris dua", "offsets": {"from": 2000, "to": 3200}},
        ]
    }
    srt = subtitle_gen.whisper_json_to_srt(data)
    assert "1\n00:00:00,000 --> 00:00:01,500\nHalo dunia" in srt
    assert "2\n00:00:02,000 --> 00:00:03,200\nBaris dua" in srt
    assert srt.count("-->") == 2


def test_whisper_json_to_srt_timestamp_fallback():
    data = {
        "transcription": [
            {"text": "Fallback", "timestamps": {"from": "00:00:01,000", "to": "00:00:02,500"}},
            {"text": "Tanpa waktu"},
        ]
    }
    srt = subtitle_gen.whisper_json_to_srt(data)
    assert "00:00:01,000 --> 00:00:02,500" in srt
    assert "Fallback" in srt
    assert "Tanpa waktu" not in srt


def test_whisper_json_to_srt_accepts_segments_list():
    data = {"segments": [{"text": "Dari segments", "offsets": {"from": 10, "to": 20}}]}
    srt = subtitle_gen.whisper_json_to_srt(data)
    assert "Dari segments" in srt


def test_convert_from_json(tmp_path):
    source = tmp_path / "hasil.json"
    source.write_text(
        json.dumps({"transcription": [{"text": "Hai", "offsets": {"from": 0, "to": 1000}}]}),
        encoding="utf-8",
    )
    output = tmp_path / "hasil.srt"

    class Args:
        from_json = str(source)
        out = str(output)

    assert subtitle_gen.convert_from_json(Args()) == 0
    assert "Hai" in output.read_text(encoding="utf-8")


def test_find_whisper_explicit_path():
    assert subtitle_gen.find_whisper("C:/tools/whisper-cli.exe") == "C:/tools/whisper-cli.exe"
