#!/usr/bin/env python3
"""
Translate SRT subtitles and optionally burn into video.
Refactored to use the 'subtitler' package.
"""

import sys
import logging
import argparse
import os
from subtitler.config import Config
from subtitler.subtitles import parse_srt, generate_srt
from subtitler.translator import translate_subtitles
from subtitler.video import burn_subtitles_to_video
from subtitler.utils import setup_logging

def main():
    parser = argparse.ArgumentParser(description="Translate SRT subtitles")
    parser.add_argument("srt", help="Path to SRT file")
    parser.add_argument("--video", help="Path to video file (optional, for burning)")
    parser.add_argument("--target-language", "-t", default="Spanish", help="Target language")
    parser.add_argument("--api-key", help="API key")
    parser.add_argument("--api-base", help="API base URL")
    parser.add_argument("--model", default="gpt-4o", help="LLM model")
    parser.add_argument("--verbose", "-v", action="store_true", help="Enable verbose logging")
    
    args = parser.parse_args()
    
    setup_logging(level=logging.DEBUG if args.verbose else logging.INFO)
    
    config = Config(
        api_key=args.api_key or os.environ.get("OPENAI_API_KEY", ""),
        api_base_url=args.api_base or "https://api.openai.com/v1",
        model=args.model,
        target_language=args.target_language
    )
    
    try:
        logging.info(f"Parsing SRT: {args.srt}")
        subtitles = parse_srt(args.srt)
        
        logging.info(f"Translating {len(subtitles)} lines to {args.target_language}")
        texts = [s['text'] for s in subtitles]
        translations = translate_subtitles(texts, config)
        
        output_srt = args.srt.replace('.srt', f'_{args.target_language.lower()}.srt')
        
        # Convert subtitles back to the format generate_srt expects
        # generate_srt expects List[Dict] with 'start' and 'end' as seconds
        # But we have 'timestamp' as string. 
        # Let's add a helper to generate_srt from parsed subtitles.
        
        with open(output_srt, 'w', encoding='utf-8') as f:
            for i, (sub, trans) in enumerate(zip(subtitles, subtitles), 1):
                # Using the original index and timestamp
                idx = subtitles[i-1]['index']
                ts = subtitles[i-1]['timestamp']
                tr = translations[i-1]
                f.write(f"{idx}\n{ts}\n{tr}\n\n")
        
        logging.info(f"✅ Translated SRT saved: {output_srt}")
        
        if args.video:
            output_video = args.video.replace('.mp4', f'_{args.target_language.lower()}_subtitled.mp4')
            burn_subtitles_to_video(args.video, output_srt, output_video)
            logging.info(f"✅ Subtitled video saved: {output_video}")
            
    except Exception as e:
        logging.error(f"Error: {e}")
        if args.verbose:
            logging.exception(e)
        sys.exit(1)

if __name__ == "__main__":
    main()
