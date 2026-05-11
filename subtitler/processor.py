import logging
from pathlib import Path
from typing import Optional, Dict
from .config import Config
from .audio import convert_video_to_audio
from .transcriber import transcribe_audio
from .translator import translate_subtitles
from .subtitles import create_sentences_from_words, generate_srt, srt_to_ass
from .video import burn_subtitles_to_video

logger = logging.getLogger(__name__)

def process_video(
    video_path: str,
    config: Config,
    output_dir: Optional[str] = None,
    burn_into_video: bool = False
) -> Dict[str, str]:
    """
    Main pipeline: transcribe, translate, generate subtitles
    
    Args:
        video_path: Path to input video
        config: Configuration settings
        output_dir: Output directory (default: same as video)
        burn_into_video: Whether to burn subtitles into video
    
    Returns:
        Dictionary with paths to generated files
    """
    video_path = Path(video_path).resolve()
    if not video_path.exists():
        raise FileNotFoundError(f"Video not found: {video_path}")
    
    # Setup output directory
    if output_dir is None:
        output_dir = video_path.parent / "output"
    output_dir = Path(output_dir)
    output_dir.mkdir(exist_ok=True)
    
    video_name = video_path.stem
    
    # Define output paths
    audio_path = output_dir / f"{video_name}.mp3"
    srt_spanish_path = output_dir / f"{video_name}_spanish.srt"
    ass_spanish_path = output_dir / f"{video_name}_spanish.ass"
    srt_dual_path = output_dir / f"{video_name}_dual.srt"
    video_output_path = output_dir / f"{video_name}_spanish_subtitled.mp4"
    
    results = {}
    
    # Step 1: Convert video to audio
    logger.info("STEP 1: Extracting audio from video")
    convert_video_to_audio(str(video_path), str(audio_path))
    results['audio'] = str(audio_path)
    
    # Step 2: Transcribe with WhisperX
    logger.info("STEP 2: Transcribing audio with WhisperX")
    words = transcribe_audio(str(audio_path), config)
    logger.info(f"Transcribed {len(words)} words")
    
    # Step 3: Create sentences
    logger.info("STEP 3: Grouping words into sentences")
    sentences = create_sentences_from_words(words)
    logger.info(f"Created {len(sentences)} sentences")
    
    # Detect source language from first segment
    src_lang = config.source_language
    
    # Step 4: Translate to target language
    logger.info(f"STEP 4: Translating to {config.target_language}")
    original_lines = [s['text'] for s in sentences]
    translated_lines = translate_subtitles(original_lines, config, src_lang)
    logger.info(f"Translated {len(translated_lines)} lines")
    
    # Step 5: Generate subtitle files
    logger.info("STEP 5: Generating subtitle files")
    generate_srt(sentences, translated_lines, str(srt_spanish_path), include_original=False)
    results['srt_spanish'] = str(srt_spanish_path)
    
    # Also generate ASS for better styling (to hide background subtitles)
    srt_to_ass(str(srt_spanish_path), str(ass_spanish_path))
    results['ass_spanish'] = str(ass_spanish_path)
    
    generate_srt(sentences, translated_lines, str(srt_dual_path), include_original=True)
    results['srt_dual'] = str(srt_dual_path)
    
    # Step 6: Optionally burn into video
    if burn_into_video:
        logger.info("STEP 6: Burning subtitles into video")
        # Use ASS file for burning to get the background box
        burn_subtitles_to_video(
            str(video_path),
            str(ass_spanish_path),
            str(video_output_path)
        )
        results['video'] = str(video_output_path)
    
    logger.info("PROCESSING COMPLETE!")
    return results
