#!/usr/bin/env python3
"""
Quick script to add Spanish subtitles to the video in this directory.
Refactored to use the 'subtitler' package.
"""

import os
import sys
import logging
from pathlib import Path
from subtitler.config import Config
from subtitler.processor import process_video
from subtitler.utils import setup_logging

def main():
    setup_logging()
    
    # Find video file in current directory
    video_extensions = ['.mp4', '.mov', '.avi', '.mkv', '.webm']
    video_files = [
        f for f in os.listdir('.')
        if Path(f).suffix.lower() in video_extensions
    ]
    
    if not video_files:
        logging.error("No video file found in current directory!")
        sys.exit(1)
    
    # Use first video found
    video_path = video_files[0]
    logging.info(f"Found video: {video_path}")
    
    # Check for API key
    api_key = os.environ.get("OPENAI_API_KEY", "")
    if not api_key:
        logging.warning("OPENAI_API_KEY environment variable not set!")
        sys.exit(1)
    
    # Create config
    config = Config(
        api_key=api_key,
        target_language="Spanish",
        whisper_model="large-v3-turbo",
        model="gpt-4o"
    )
    
    # Process video
    try:
        process_video(
            video_path=video_path,
            config=config,
            output_dir="./output",
            burn_into_video=False
        )
        logging.info("✅ Done! Check the 'output' folder for results.")
    except Exception as e:
        logging.error(f"Failed to process video: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
