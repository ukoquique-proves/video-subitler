#!/usr/bin/env python3
"""
Fix overlapping subtitle timestamps in SRT files.
Refactored to use the 'subtitler' package.
"""

import sys
import logging
from subtitler.subtitles import fix_overlaps
from subtitler.utils import setup_logging

def main():
    if len(sys.argv) < 2:
        print("Usage: python fix_overlaps.py <srt_file>")
        sys.exit(1)
    
    setup_logging()
    srt_path = sys.argv[1]
    
    try:
        output_path = fix_overlaps(srt_path)
        print(f"✅ Fixed overlaps: {output_path}")
    except Exception as e:
        logging.error(f"Error fixing overlaps: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
