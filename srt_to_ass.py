#!/usr/bin/env python3
"""
Convert SRT to ASS format with background box for subtitles.
Refactored to use the 'subtitler' package.
"""

import sys
import logging
from subtitler.subtitles import srt_to_ass
from subtitler.utils import setup_logging

def main():
    if len(sys.argv) < 2:
        print("Usage: python srt_to_ass.py <srt_file>")
        sys.exit(1)
    
    setup_logging()
    srt_path = sys.argv[1]
    
    try:
        output_path = srt_to_ass(srt_path)
        print(f"✅ Converted to ASS: {output_path}")
    except Exception as e:
        logging.error(f"Error converting to ASS: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
