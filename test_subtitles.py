#!/usr/bin/env python3
"""
Test script for subtitle processing.
Refactored to use the 'subtitler' package.
"""

import os
import subprocess
import sys
import logging
import re
from subtitler.utils import setup_logging, parse_srt_time
from subtitler.subtitles import srt_to_ass
from subtitler.video import burn_subtitles_to_video

def create_test_video(source_video, duration=30, output="test_output/test_clip.mp4"):
    """Extract a short clip from source video for testing"""
    logging.info(f"Creating {duration}s test clip from source video...")
    
    # Ensure test_output directory exists
    os.makedirs("test_output", exist_ok=True)
    
    cmd = [
        'ffmpeg', '-y',
        '-i', source_video,
        '-t', str(duration),
        '-c:v', 'libx264',
        '-c:a', 'aac',
        output
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        logging.error(f"Error creating test clip: {result.stderr}")
        return None
    
    logging.info(f"Test clip created: {output}")
    return output

def create_test_srt(source_srt, duration=30, output="test_output/test_subtitles.srt"):
    """Extract subtitles within the test duration"""
    logging.info("Extracting subtitles for test duration...")
    
    with open(source_srt, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Parse and filter subtitles
    # Split by any newline format and look for blocks
    blocks = re.split(r'\n\s*\n', content.strip())
    test_blocks = []
    
    for block in blocks:
        lines = block.strip().split('\n')
        if len(lines) >= 2:
            # Parse timestamp
            timestamp_line = lines[1]
            match = re.search(r'(\d{2}:\d{2}:\d{2}[,.]\d{3}) --> ', timestamp_line)
            if match:
                start_time = parse_srt_time(match.group(1))
                if start_time < duration:
                    test_blocks.append(block)
    
    # Renumber subtitles
    output_blocks = []
    for i, block in enumerate(test_blocks, 1):
        lines = block.strip().split('\n')
        lines[0] = str(i)
        output_blocks.append('\n'.join(lines))
    
    with open(output, 'w', encoding='utf-8') as f:
        f.write('\n\n'.join(output_blocks) + '\n')
    
    logging.info(f"Test subtitles created: {output} ({len(test_blocks)} entries)")
    return output

def test_subtitle_burn(video, srt, output="test_output/test_output.mp4", use_background=True):
    """Test burning subtitles into video"""
    logging.info("Testing subtitle burn...")
    logging.info(f"   Video: {video}")
    logging.info(f"   SRT: {srt}")
    logging.info(f"   Background box: {'Yes' if use_background else 'No'}")
    
    # Convert SRT to ASS for proper background support
    if use_background and srt.endswith('.srt'):
        ass_file = srt.replace('.srt', '.ass')
        srt_to_ass(srt, ass_file)
        subtitle_file = ass_file
        logging.info(f"   Converted to ASS for background: {ass_file}")
    else:
        subtitle_file = srt
    
    try:
        burn_subtitles_to_video(video, subtitle_file, output)
        logging.info(f"Burn test complete: {output}")
        return output
    except Exception as e:
        logging.error(f"Error burning subtitles: {e}")
        return None

def main():
    setup_logging()

    # Find video and srt - check current dir and output/
    video_files = [f for f in os.listdir('.') if f.endswith('.mp4') and 'subtitled' not in f]

    # Also check output/ directory
    if os.path.exists('output'):
        output_videos = [os.path.join('output', f) for f in os.listdir('output')
                         if f.endswith('.mp4') and 'subtitled' not in f]
        video_files.extend(output_videos)

    srt_files = [f for f in os.listdir('.') if f.endswith('.srt')]

    if not video_files:
        logging.error("No source video found!")
        return

    source_video = video_files[0]
    source_srt = srt_files[0] if srt_files else None

    logging.info(f"Using source video: {source_video}")
    if source_srt:
        logging.info(f"Using source SRT: {source_srt}")

    test_video = create_test_video(source_video)
    if test_video and source_srt:
        test_srt = create_test_srt(source_srt)
        test_subtitle_burn(test_video, test_srt)

if __name__ == "__main__":
    main()
