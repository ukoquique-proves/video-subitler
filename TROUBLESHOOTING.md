# Troubleshooting Guide

## Problem 1: Video file won't open / "moov atom not found" error

### Symptoms
- Clicking on the subtitled video file doesn't open it
- `ffprobe` shows error: `moov atom not found`
- The video file is smaller than expected

### Cause
The video burning process was interrupted before completion. FFmpeg writes the `moov atom` (movie metadata) at the end of the file. If the process is canceled or crashes before finishing, the file is incomplete and unplayable.

### Solution: Re-burn subtitles using existing SRT

Since we already have the Spanish SRT file with correct timestamps, we don't need to re-translate. Just re-run the ffmpeg command:

```bash
# Remove corrupted file
rm -f "Dr. Joe Dispenza Meditations - My 5 Biggest Mistakes_spanish_subtitled.mp4"

# Re-burn subtitles (takes ~2-3 minutes for a 12min video)
ffmpeg -y -i "Dr. Joe Dispenza Meditations - My 5 Biggest Mistakes.mp4" \
  -vf "subtitles=original_subtitles.spanish_fixed.ass" \
  -c:a copy \
  "Dr. Joe Dispenza Meditations - My 5 Biggest Mistakes_spanish_subtitled.mp4"
```

---

## Problem 2: Multiple subtitles appear at the same time

### Symptoms
- Spanish subtitle appears while previous one is still visible
- Subtitles overlap and become hard to read
- Confusing display with multiple text blocks

### Cause
YouTube auto-generated subtitles often have overlapping timestamps. For example:
- Subtitle 1: `00:00:00,400 --> 00:00:05,440`
- Subtitle 2: `00:00:02,800 --> 00:00:08,320` (starts before #1 ends)

### Solution: Fix overlapping timestamps

```bash
# Fix overlaps in SRT file
python fix_overlaps.py original_subtitles.spanish.srt

# Output: original_subtitles.spanish_fixed.srt
```

This adjusts end times to not overlap with next subtitle's start time.

---

## Problem 3: English subtitles visible behind Spanish subtitles

### Symptoms
- Original English subtitles show through
- Both languages visible simultaneously
- Hard to read Spanish text

### Cause
The original video has English subtitles "burned in" (part of the video image). SRT format cannot add background boxes to cover them.

### Solution: Use ASS format with opaque background box

The project now uses the ASS format with a specific style to mask existing subtitles:

```bash
# Convert SRT to ASS with opaque black background box
python srt_to_ass.py original_subtitles.spanish_fixed.srt

# Burn with ASS (background hides English subtitles)
ffmpeg -y -i "video.mp4" \
  -vf "subtitles=original_subtitles.spanish_fixed.ass" \
  -c:a copy \
  "video_spanish_subtitled.mp4"
```

The updated ASS style includes:
- `BackColour=&H00000000` - Fully opaque black background.
- `BorderStyle=3` - Opaque box style (instead of just an outline).
- `Outline=10` - Large padding for the box to ensure full coverage of underlying text.
- `Fontsize=36` - Large text for high-resolution (4K) videos.
- `MarginV=50` - Positions the box higher to cover standard subtitle areas.

### Faster Alternative: Use external SRT file (no burning)

Instead of burning subtitles into the video, you can use the SRT file externally:

1. Keep both files in the same folder:
   - `video.mp4`
   - `video.srt` (rename SRT to match video name)

2. Most video players (VLC, MPV, etc.) will automatically load the subtitles

**Advantages:**
- Instant (no processing time)
- Easy to edit subtitles later
- No quality loss from re-encoding

**To use:**
```bash
# Rename SRT to match video
cp original_subtitles.spanish.srt "Dr. Joe Dispenza Meditations - My 5 Biggest Mistakes.srt"

# Open with VLC (subtitles load automatically)
vlc "Dr. Joe Dispenza Meditations - My 5 Biggest Mistakes.mp4"
```

---

## Best Practices

### 1. Always test before full processing
Use the test suite to verify subtitle display before burning the full video:

```bash
# Create 30-second test clip with subtitles
python test_subtitles.py --duration 30

# Check test_output/test_output.mp4
# If OK, proceed with full video
```

### 2. Keep source files (SRT and ASS)
Always keep the generated subtitle files. They are the "source of truth":

| File | Purpose | Keep? |
|------|---------|-------|
| `original_subtitles.en.srt` | English subtitles from YouTube | ✅ Yes |
| `original_subtitles.spanish.srt` | Spanish translation (raw) | ✅ Yes |
| `original_subtitles.spanish_fixed.srt` | Fixed overlaps | ✅ Yes |
| `original_subtitles.spanish_fixed.ass` | ASS with background | ✅ Yes |
| `video_spanish_subtitled.mp4` | Burned video | ⚠️ Can regenerate |

### 3. Verify video before deleting originals
```bash
# Quick check if video is valid
ffprobe -v error "video_spanish_subtitled.mp4" && echo "OK" || echo "CORRUPTED"
```

### 4. Use external SRT for quick testing
Before burning, test with external SRT:
```bash
# Copy SRT with same name as video
cp original_subtitles.spanish_fixed.srt "video.srt"

# Test in VLC - subtitles should appear automatically
vlc video.mp4
```

### 5. Burn only when needed
Burning is only necessary if you need:
- A single self-contained video file
- Subtitles to work on all players (not just VLC/MPV)
- To share/upload the video

### 6. Create backups regularly
```bash
# Backup project (excludes large video files)
./CREATE_BACKUP.sh
```

---

## Quick Reference Commands

### Full workflow (YouTube video with subtitles)
```bash
# 1. Download subtitles from YouTube
yt-dlp --write-auto-sub --sub-lang en --skip-download -o "original_subtitles" "https://youtube.com/watch?v=VIDEO_ID"

# 2. Translate to Spanish
python translate_srt.py original_subtitles.en.srt --video "video.mp4" --burn --api-key "your-groq-key"

# 3. Fix overlaps
python fix_overlaps.py original_subtitles.spanish.srt

# 4. Convert to ASS for background
python srt_to_ass.py original_subtitles.spanish_fixed.srt

# 5. Test
python test_subtitles.py --duration 30

# 6. Burn full video
ffmpeg -y -i "video.mp4" -vf "subtitles=original_subtitles.spanish_fixed.ass" -c:a copy "video_spanish_subtitled.mp4"
```

### One-liner for re-burning
```bash
ffmpeg -y -i "output/Dr. Joe Dispenza Meditations - My 5 Biggest Mistakes.mp4" -vf "subtitles=original_subtitles.spanish_fixed.ass" -c:a copy "output/Dr. Joe Dispenza Meditations - My 5 Biggest Mistakes_spanish_subtitled.mp4"
```
