import logging
import torch
import whisperx
from typing import List, Dict
from whisperx.audio import load_audio as whisperx_load_audio, SAMPLE_RATE as WHISPERX_SR
from .config import Config
from .audio import split_audio_by_silence

logger = logging.getLogger(__name__)

def transcribe_audio(audio_path: str, config: Config) -> List[Dict]:
    """Transcribe audio using WhisperX with word-level timestamps"""
    device = "cuda" if torch.cuda.is_available() else "cpu"
    logger.info(f"Using device: {device}")
    
    if device == "cuda":
        gpu_mem = torch.cuda.get_device_properties(0).total_memory / (1024**3)
        batch_size = 16 if gpu_mem > 8 else 2
        compute_type = "float16" if torch.cuda.is_bf16_supported() else "int8"
        logger.info(f"GPU memory: {gpu_mem:.2f} GB, batch size: {batch_size}")
    else:
        batch_size = 1
        compute_type = "int8"
        logger.info(f"CPU mode, batch size: {batch_size}")
    
    # Load model
    model_name = config.whisper_model
    whisper_language = None if config.whisper_language == 'auto' else config.whisper_language
    
    vad_options = {"vad_onset": 0.500, "vad_offset": 0.363}
    asr_options = {"temperatures": [0], "initial_prompt": ""}
    
    model = whisperx.load_model(
        model_name, device,
        compute_type=compute_type,
        language=whisper_language,
        vad_options=vad_options,
        asr_options=asr_options
    )
    
    # Split audio and transcribe segments
    segments = split_audio_by_silence(audio_path)
    all_results = []
    
    for start, end in segments:
        logger.info(f"Transcribing segment {start:.2f}s - {end:.2f}s")
        
        # Load audio segment
        full_audio = whisperx_load_audio(audio_path, sr=WHISPERX_SR)
        start_sample = int(start * WHISPERX_SR)
        end_sample = int(end * WHISPERX_SR)
        audio_segment = full_audio[start_sample:end_sample]
        
        # Transcribe
        result = model.transcribe(audio_segment, batch_size=batch_size, print_progress=False)
        
        # Align for word-level timestamps
        if result.get('segments'):
            detected_lang = result.get('language', 'en')
            model_a, metadata = whisperx.load_align_model(
                language_code=detected_lang,
                device=device
            )
            result = whisperx.align(
                result["segments"], model_a, metadata,
                audio_segment, device,
                return_char_alignments=False
            )
            del model_a
        
        # Adjust timestamps
        for segment in result.get('segments', []):
            segment['start'] += start
            segment['end'] += start
            for word in segment.get('words', []):
                if 'start' in word:
                    word['start'] += start
                if 'end' in word:
                    word['end'] += start
        
        all_results.append(result)
    
    # Cleanup
    del model
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    
    # Combine results
    combined = {'segments': []}
    for r in all_results:
        combined['segments'].extend(r.get('segments', []))
    
    # Extract word-level data
    words = extract_words_from_result(combined)
    return words

def extract_words_from_result(result: Dict) -> List[Dict]:
    """Extract word-level data from WhisperX result"""
    all_words = []
    
    for segment in result.get('segments', []):
        speaker_id = segment.get('speaker_id', None)
        
        for word in segment.get('words', []):
            word_text = word.get("word", "")
            
            # Skip very long words (likely errors)
            if len(word_text) > 30:
                continue
            
            # Clean French guillemets if present
            word_text = word_text.replace('»', '').replace('«', '')
            
            if 'start' not in word and 'end' not in word:
                if all_words:
                    word_dict = {
                        'text': word_text,
                        'start': all_words[-1]['end'],
                        'end': all_words[-1]['end'],
                        'speaker_id': speaker_id
                    }
                    all_words.append(word_dict)
            else:
                word_dict = {
                    'text': word_text,
                    'start': word.get('start', all_words[-1]['end'] if all_words else 0),
                    'end': word.get('end', 0),
                    'speaker_id': speaker_id
                }
                all_words.append(word_dict)
    
    return all_words
