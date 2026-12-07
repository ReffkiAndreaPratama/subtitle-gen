# Changelog

All notable changes to Subtitle Gen are documented here.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and this project uses [Semantic Versioning](https://semver.org/).

## [1.0.1] - 2026-12-06

### Changed

- `.gitignore` now excludes `tools/` and `*.bin` (local whisper.cpp binaries and models)
  and the READMEs explain where to put them.

## [1.0.0] - 2026-12-06

### Added

- Generate SRT subtitles from video/audio with whisper.cpp and ffmpeg.
- Convert an existing whisper.cpp JSON to SRT without ffmpeg/whisper.
- Millisecond-accurate SRT timestamps with timestamp fallback for segments without offsets.
- Clear error messages when ffmpeg, whisper.cpp or the model is missing.
- Pytest suite for the conversion helpers.
- GitHub Actions CI workflow.
- English and Indonesian READMEs, MIT license.

[1.0.0]: https://github.com/ReffkiAndreaPratama/subtitle-gen/releases/tag/v1.0.0
