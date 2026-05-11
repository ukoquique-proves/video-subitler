import logging
import subprocess
from typing import Optional
from .config import Config

logger = logging.getLogger(__name__)

def burn_subtitles_to_video(
    video_path: str,
    subtitle_path: str,
    output_path: str,
    style: Optional[str] = None
) -> str:
    """Burn subtitles into video using ffmpeg. Supports SRT and ASS."""
    logger.info("Burning subtitles into video...")
    
    # Escape path for ffmpeg
    subtitle_path_escaped = subtitle_path.replace('\\', '/').replace(':', r'\:')
    
    # Base filter string
    vf_filter = f"subtitles='{subtitle_path_escaped}'"
    
    # Add style only for SRT files if provided
    if subtitle_path.lower().endswith('.srt') and style:
        vf_filter += f":force_style='{style}'"
    elif subtitle_path.lower().endswith('.srt') and not style:
        # Default style for SRT if none provided
        default_style = "Fontsize=24,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,Outline=2"
        vf_filter += f":force_style='{default_style}'"
    
    cmd = [
        'ffmpeg', '-y',
        '-i', video_path,
        '-vf', vf_filter,
        '-c:a', 'copy',
        output_path
    ]
    
    try:
        subprocess.run(cmd, check=True, capture_output=True)
    except subprocess.CalledProcessError as e:
        logger.error(f"FFmpeg error: {e.stderr.decode()}")
        raise
        
    logger.info(f"Video with subtitles saved to: {output_path}")
    return output_path
