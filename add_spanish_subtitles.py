#!/usr/bin/env python3
"""
Video Subtitle Translator - Add Spanish subtitles to video
Refactored version using the 'subtitler' package.
"""

import os
import argparse
import logging
from subtitler.config import Config
from subtitler.processor import process_video
from subtitler.utils import setup_logging

def main():
    parser = argparse.ArgumentParser(
        description="Add Spanish subtitles to a video"
    )
    parser.add_argument(
        "video",
        help="Path to the video file"
    )
    parser.add_argument(
        "--output-dir", "-o",
        default=None,
        help="Output directory (default: ./output)"
    )
    parser.add_argument(
        "--burn", "-b",
        action="store_true",
        help="Burn subtitles into video"
    )
    parser.add_argument(
        "--api-key",
        default=None,
        help="OpenAI API key (default: from OPENAI_API_KEY env var)"
    )
    parser.add_argument(
        "--model", "-m",
        default="gpt-4o",
        help="LLM model for translation (default: gpt-4o)"
    )
    parser.add_argument(
        "--target-language", "-t",
        default="Spanish",
        help="Target language for translation (default: Spanish)"
    )
    parser.add_argument(
        "--whisper-model", "-w",
        default="large-v3-turbo",
        help="Whisper model for transcription (default: large-v3-turbo)"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose logging"
    )
    
    args = parser.parse_args()
    
    # Setup logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    setup_logging(level=log_level)
    
    # Create config
    config = Config(
        api_key=args.api_key or os.environ.get("OPENAI_API_KEY", ""),
        model=args.model,
        target_language=args.target_language,
        whisper_model=args.whisper_model
    )
    
    # Process video
    try:
        process_video(
            video_path=args.video,
            config=config,
            output_dir=args.output_dir,
            burn_into_video=args.burn
        )
    except Exception as e:
        logging.error(f"Failed to process video: {e}")
        if args.verbose:
            logging.exception(e)
        exit(1)

if __name__ == "__main__":
    main()
