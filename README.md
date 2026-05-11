# Video Subtitle Translator

Add translated Spanish subtitles to any video using existing YouTube subtitles or WhisperX transcription, with LLM translation.

Based on code from [VideoLingo](https://github.com/Huanshere/VideoLingo).

## Quick Start (Recommended)

### Method 1: Download YouTube Subtitles + Translate (Fastest)

If your video is from YouTube and has subtitles available:

```bash
# 1. Download subtitles from YouTube
yt-dlp --write-auto-sub --sub-lang en --skip-download --sub-format srt -o "original_subtitles" "https://www.youtube.com/watch?v=VIDEO_ID"

# 2. Translate and burn into video
.venv/bin/python translate_srt.py original_subtitles.en.srt --video "video.mp4" --burn --api-key "your-groq-api-key"
```

### Method 2: Transcribe + Translate (For non-YouTube videos)

```bash
.venv/bin/python add_spanish_subtitles.py "video.mp4" --burn
```

## Installation

### Prerequisites
- Python 3.10+
- FFmpeg (required for audio/video processing)
- CUDA-capable GPU (recommended for transcription, not needed for translation-only)

### Install dependencies

```bash
# Using uv (recommended)
uv venv && uv pip install openai json-repair

# Or using pip
pip install openai json-repair
```

## Scripts

### `translate_srt.py` - Translate existing SRT subtitles

Fast method when you already have subtitles (e.g., from YouTube).

```bash
# Translate SRT to Spanish
.venv/bin/python translate_srt.py original_subtitles.en.srt --lang Spanish --api-key "your-key"

# Translate and burn into video
.venv/bin/python translate_srt.py original_subtitles.en.srt --video "video.mp4" --burn --api-key "your-key"

# Translate to different language
.venv/bin/python translate_srt.py subtitles.en.srt --lang French --api-key "your-key"
```

**Options:**
- `--video, -v`: Video file to burn subtitles into
- `--output, -o`: Output SRT file path
- `--lang, -l`: Target language (default: Spanish)
- `--api-key`: Groq API key (or set GROQ_API_KEY env var)
- `--model, -m`: Model to use (default: llama-3.3-70b-versatile)
- `--base-url`: API base URL (default: Groq API)
- `--burn, -b`: Burn subtitles into video

### `add_spanish_subtitles.py` - Full pipeline (transcribe + translate)

For videos without existing subtitles. Uses WhisperX for transcription.

```bash
.venv/bin/python add_spanish_subtitles.py "video.mp4" --burn
```

## API Key

This project uses **Groq API** (free tier available) by default for fast, low-cost translation:

```bash
# Set environment variable
export GROQ_API_KEY="your-groq-api-key"

# Or pass directly
.venv/bin/python translate_srt.py subtitles.en.srt --api-key "your-key"
```

Get a free Groq API key at: https://console.groq.com/

## Output Files

### Method 1 (translate_srt.py):
- `original_subtitles.spanish.srt` - Spanish subtitles
- `video_spanish_subtitled.mp4` - Video with burned subtitles (if `--burn`)

### Method 2 (add_spanish_subtitles.py):
- `{video_name}.mp3` - Extracted audio
- `{video_name}_spanish.srt` - Spanish subtitles
- `{video_name}_dual.srt` - Dual subtitles (Spanish + original)
- `{video_name}_spanish_subtitled.mp4` - Video with burned subtitles

## How It Works

### Method 1: YouTube Subtitles → Translate
1. **Download**: Uses yt-dlp to download existing YouTube subtitles
2. **Parse**: Reads SRT format subtitle file
3. **Translate**: Translates each line using Groq LLM (Llama 3.3 70B)
4. **Generate**: Creates new SRT file with translations
5. **Burn** (optional): Burns subtitles into video using FFmpeg

### Method 2: Full Pipeline
1. **Audio Extraction**: Converts video to audio using FFmpeg
2. **Transcription**: Uses WhisperX for word-level transcription
3. **Sentence Grouping**: Groups words into subtitle sentences
4. **Translation**: Translates using LLM
5. **SRT Generation**: Creates subtitle files
6. **Video Burning** (optional): Burns subtitles into video

## Example Session

```bash
# Download subtitles from YouTube
$ yt-dlp --write-auto-sub --sub-lang en --skip-download -o "subs" "https://www.youtube.com/watch?v=5nUixEEU03Y"
[download] Destination: subs.en.srt

# Translate to Spanish and burn into local video
$ .venv/bin/python translate_srt.py subs.en.srt --video "video.mp4" --burn --api-key "gsk_xxx"
📖 Reading SRT: subs.en.srt
📝 Found 283 subtitles
🔄 Translating to Spanish...
   Translating chunk 1/15
   ...
   Translating chunk 15/15
✅ SRT saved: subs.spanish.srt
🎬 Burning subtitles into video...
✅ Video saved: video_spanish_subtitled.mp4
```

## Configuration

Edit scripts to change:
- `model`: LLM model (default: llama-3.3-70b-versatile for Groq)
- `target_language`: Target language for translation
- `chunk_size`: Number of subtitles per API call (default: 20)
