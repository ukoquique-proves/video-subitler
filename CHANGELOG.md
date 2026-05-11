# Changelog

All notable changes to the Video_Subtitler project will be documented in this file.

## [2.0.0] - 2026-05-11

### Architecture - Major Refactor

**Package Structure:**
```
Video_Subtitler/
├── subtitler/                 # Core package
│   ├── __init__.py
│   ├── config.py              # Config class for settings
│   ├── processor.py           # Main video processing pipeline
│   ├── subtitles.py           # SRT/ASS handling, overlap fixes
│   ├── translator.py          # LLM translation logic
│   ├── transcriber.py         # WhisperX transcription
│   ├── audio.py               # Audio extraction/processing
│   ├── video.py               # FFmpeg video operations
│   └── utils.py               # Logging and utilities
├── add_spanish_subtitles.py   # CLI wrapper
├── translate_srt.py           # CLI wrapper
├── fix_overlaps.py            # CLI wrapper
├── srt_to_ass.py              # CLI wrapper
├── test_subtitles.py          # Test suite
└── CREATE_BACKUP.sh           # Backup script
```

### Changed
- All scripts refactored into thin CLI wrappers importing from `subtitler` package
- Core logic moved to dedicated modules for better maintainability
- `translate_srt.py` now uses Groq API by default (free tier available)
- Test files saved to `test_output/` folder instead of root

### Added
- **Aggressive Subtitle Masking**:
    - Font size: `36` for better readability on high-resolution (4K) videos.
    - Opaque background boxes (`BorderStyle=3`) in ASS format.
    - **Large padding (`Outline=45`)** - ~1cm on each side to fully cover burned-in English subtitles.
    - Vertical margin (`MarginV=60`) to better cover the standard subtitle area.
    - Shadow: `0` (box centered, no offset).
- `subtitler/` package with modular architecture
- `srt_to_ass.py` - Convert SRT to ASS format with background box
- `fix_overlaps.py` - Fix overlapping subtitle timestamps
- `test_subtitles.py` - Test suite for subtitle processing
- `CREATE_BACKUP.sh` - Backup script excluding large media files
- `CHANGELOG.md` - This file

### Fixed
- Overlapping subtitle timestamps causing multiple subtitles to display
- Background box for Spanish subtitles to hide English (using ASS format)
- **Bug Fix**: Resolved `NameError` in `subtitler/video.py` where `Optional` was not defined.
- **Bug Fix**: Improved SRT time parsing in `subtitler/utils.py` to handle both `,` and `.` millisecond separators.

### Benefits of New Architecture
- **Modularity**: Each component is independent and testable
- **Reusability**: Package can be imported in other projects
- **Maintainability**: Changes to one module don't affect others
- **Testability**: Unit tests can target specific modules
- **CLI flexibility**: Scripts are thin wrappers, easy to modify

## [1.0.0] - 2026-05-10

### Added
- `add_spanish_subtitles.py` - Full pipeline for transcription and translation
- `translate_srt.py` - Translate existing SRT files using LLM
- `run_spanish_subtitles.py` - Quick-run script for local video
- `README.md` - Project documentation
- `TROUBLESHOOTING.md` - Troubleshooting guide
- `requirements.txt` - Python dependencies

### Features
- Download YouTube subtitles with `yt-dlp`
- Translate subtitles to Spanish using Groq API (Llama 3.3 70B)
- Burn subtitles into video using ffmpeg
- Support for multiple target languages

---

## Version History Summary

| Version | Date | Key Changes |
|---------|------|-------------|
| 1.0.0 | 2026-05-10 | Initial release with monolithic scripts |
| 2.0.0 | 2026-05-11 | Package architecture, ASS format, overlap fixes, test suite |

## Migration Guide

### From v1.0.0 to v2.0.0

The CLI scripts remain backward compatible. The main change is internal architecture.

**Old (v1.0.0):**
```python
# All logic was in the script file
def translate_text(...):
    # 100+ lines of code
```

**New (v2.0.0):**
```python
# Script is now a thin wrapper
from subtitler.translator import translate_subtitles
from subtitler.config import Config

translations = translate_subtitles(texts, config)
```

### Using the Package in Your Code

```python
from subtitler import Config, process_video
from subtitler.subtitles import parse_srt, fix_overlaps, srt_to_ass
from subtitler.translator import translate_subtitles

# Translate subtitles
config = Config(
    api_key="your-groq-key",
    api_base_url="https://api.groq.com/openai/v1",
    model="llama-3.3-70b-versatile",
    target_language="Spanish"
)
subtitles = parse_srt("subtitles.en.srt")
translations = translate_subtitles([s['text'] for s in subtitles], config)
```

### From SRT to ASS (for background boxes)

```bash
# Convert SRT to ASS with background
python srt_to_ass.py original_subtitles.spanish_fixed.srt

# Burn with ASS (background box will hide English subtitles)
ffmpeg -y -i "video.mp4" -vf "subtitles=original_subtitles.spanish_fixed.ass" -c:a copy "video_spanish.mp4"
```

### Fix Overlapping Timestamps

```bash
# Fix overlaps in SRT
python fix_overlaps.py original_subtitles.spanish.srt

# Output: original_subtitles.spanish_fixed.srt
```

### Use Test Suite Before Full Processing

```bash
# Test with 30-second clip
python test_subtitles.py --duration 30

# Check test_output/test_output.mp4 before processing full video
```
