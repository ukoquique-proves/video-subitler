import os
import subprocess
import logging
from typing import List, Tuple
from pydub import AudioSegment
from pydub.silence import detect_silence

logger = logging.getLogger(__name__)

def convert_video_to_audio(video_path: str, output_audio: str) -> str:
    """Convert video to audio using ffmpeg"""
    if os.path.exists(output_audio):
        logger.info(f"Audio already exists: {output_audio}")
        return output_audio
    
    logger.info(f"Converting video to audio: {video_path}")
    os.makedirs(os.path.dirname(output_audio), exist_ok=True)
    
    cmd = [
        'ffmpeg', '-y', '-i', video_path, '-vn',
        '-c:a', 'libmp3lame', '-b:a', '32k',
        '-ar', '16000', '-ac', '1',
        output_audio
    ]
    
    try:
        subprocess.run(cmd, check=True, capture_output=True)
    except subprocess.CalledProcessError:
        logger.warning("libmp3lame not available, falling back to WAV")
        # Fallback to WAV if libmp3lame not available
        cmd = [
            'ffmpeg', '-y', '-i', video_path, '-vn',
            '-c:a', 'pcm_s16le', '-ar', '16000', '-ac', '1',
            '-f', 'wav', output_audio
        ]
        subprocess.run(cmd, check=True, capture_output=True)
    
    logger.info(f"Audio saved to: {output_audio}")
    return output_audio

def split_audio_by_silence(audio_path: str, target_len: float = 30*60, window: float = 60) -> List[Tuple[float, float]]:
    """Split audio into segments at silence points"""
    audio = AudioSegment.from_file(audio_path)
    duration = len(audio) / 1000.0  # Convert ms to seconds
    
    if duration <= target_len + window:
        return [(0, duration)]
    
    segments = []
    pos = 0.0
    safe_margin = 0.5
    
    while pos < duration:
        if duration - pos <= target_len:
            segments.append((pos, duration))
            break
        
        threshold = pos + target_len
        window_start = int((threshold - window) * 1000)
        window_end = int((threshold + window) * 1000)
        
        silence_regions = detect_silence(
            audio[window_start:window_end],
            min_silence_len=int(safe_margin * 1000),
            silence_thresh=-30
        )
        silence_regions = [
            (s/1000 + (threshold - window), e/1000 + (threshold - window))
            for s, e in silence_regions
        ]
        
        valid_regions = [
            (start, end) for start, end in silence_regions
            if (end - start) >= (safe_margin * 2) and threshold <= start + safe_margin <= threshold + window
        ]
        
        if valid_regions:
            start, end = valid_regions[0]
            split_at = start + safe_margin
        else:
            split_at = threshold
        
        segments.append((pos, split_at))
        pos = split_at
    
    logger.info(f"Split audio into {len(segments)} segments")
    return segments
