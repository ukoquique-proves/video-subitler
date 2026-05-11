import logging
import re
from typing import List, Dict, Optional
from .utils import format_srt_time, convert_to_ass_time, parse_srt_time

logger = logging.getLogger(__name__)

def create_sentences_from_words(words: List[Dict], max_words: int = 15) -> List[Dict]:
    """Group words into sentences for subtitles"""
    if not words:
        return []
    
    sentences = []
    current_sentence = []
    
    for word in words:
        current_sentence.append(word)
        
        # Check if we should end the sentence
        word_text = word['text'].rstrip()
        should_end = (
            len(current_sentence) >= max_words or
            word_text.endswith('.') or
            word_text.endswith('!') or
            word_text.endswith('?')
        )
        
        if should_end:
            # Create sentence entry
            sentence_text = ' '.join(w['text'] for w in current_sentence)
            sentence = {
                'text': sentence_text,
                'start': current_sentence[0]['start'],
                'end': current_sentence[-1]['end']
            }
            sentences.append(sentence)
            current_sentence = []
    
    # Handle remaining words
    if current_sentence:
        sentence_text = ' '.join(w['text'] for w in current_sentence)
        sentence = {
            'text': sentence_text,
            'start': current_sentence[0]['start'],
            'end': current_sentence[-1]['end']
        }
        sentences.append(sentence)
    
    return sentences

def generate_srt(
    sentences: List[Dict],
    translations: List[str],
    output_path: str,
    include_original: bool = False
) -> str:
    """Generate SRT subtitle file"""
    srt_content = []
    
    for i, (sentence, translation) in enumerate(zip(sentences, translations), 1):
        start_time = format_srt_time(sentence['start'])
        end_time = format_srt_time(sentence['end'])
        
        if include_original:
            # Dual subtitle format
            srt_content.append(f"{i}")
            srt_content.append(f"{start_time} --> {end_time}")
            srt_content.append(translation)
            srt_content.append(sentence['text'])
            srt_content.append("")
        else:
            # Single subtitle format
            srt_content.append(f"{i}")
            srt_content.append(f"{start_time} --> {end_time}")
            srt_content.append(translation)
            srt_content.append("")
    
    srt_text = "\n".join(srt_content)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(srt_text)
    
    logger.info(f"Saved SRT file: {output_path}")
    return output_path

def parse_srt(srt_path: str) -> List[Dict]:
    """Parse SRT file into list of subtitle blocks"""
    with open(srt_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Split by double newlines to get blocks
    blocks = re.split(r'\n\n+', content.strip())
    subtitles = []
    
    for block in blocks:
        lines = block.strip().split('\n')
        if len(lines) >= 3:
            try:
                index = int(lines[0])
                timestamp = lines[1]
                text = ' '.join(lines[2:])  # Join multi-line text
                subtitles.append({
                    'index': index,
                    'timestamp': timestamp,
                    'text': text
                })
            except ValueError:
                continue
    
    return subtitles

def fix_overlaps(srt_path: str, output_path: Optional[str] = None) -> str:
    """Fix overlapping timestamps in SRT file"""
    with open(srt_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Split into blocks
    blocks = re.split(r'\n\n+', content.strip())
    subtitles = []
    
    for block in blocks:
        lines = block.strip().split('\n')
        if len(lines) >= 3:
            index = int(lines[0])
            timestamp_line = lines[1]
            text = '\n'.join(lines[2:])
            
            # Parse timestamp
            match = re.match(r'(\d{2}:\d{2}:\d{2},\d{3}) --> (\d{2}:\d{2}:\d{2},\d{3})', timestamp_line)
            if match:
                start_str, end_str = match.groups()
                start = parse_srt_time(start_str)
                end = parse_srt_time(end_str)
                subtitles.append({
                    'index': index,
                    'start': start,
                    'end': end,
                    'text': text,
                })
    
    # Fix overlaps: set end time to min(original end, next start)
    for i in range(len(subtitles) - 1):
        current = subtitles[i]
        next_sub = subtitles[i + 1]
        
        # If current overlaps with next, adjust end time
        if current['end'] > next_sub['start']:
            # Add small gap (0.1s) to prevent touching
            new_end = next_sub['start'] - 0.1
            # Don't make it too short (min 1 second)
            if new_end - current['start'] < 1.0:
                new_end = current['start'] + 1.0
            current['end'] = new_end
    
    # Rebuild SRT
    output = []
    for sub in subtitles:
        output.append(str(sub['index']))
        output.append(f"{format_srt_time(sub['start'])} --> {format_srt_time(sub['end'])}")
        output.append(sub['text'])
        output.append('')
    
    if output_path is None:
        output_path = srt_path.replace('.srt', '_fixed.srt')
        
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(output))
    
    logger.info(f"Fixed {len(subtitles)} subtitles, output: {output_path}")
    return output_path

def srt_to_ass(srt_path: str, output_path: Optional[str] = None, font_size: int = 36, margin_v: int = 60) -> str:
    """Convert SRT to ASS with a large background box to hide existing burned-in subtitles"""
    
    with open(srt_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    if output_path is None:
        output_path = srt_path.replace('.srt', '.ass')
    
    # ASS header with style that includes an opaque background box (BorderStyle=3)
    # PrimaryColour: White (&H00FFFFFF)
    # BackColour: Black, fully opaque (&H00000000)
    # BorderStyle: 3 (Opaque box)
    # Outline: 45 (Large padding of ~1cm on each side to ensure English subs are covered)
    # Shadow: 0 (No offset, keep the box centered)
    # Fontsize: 36 (Large text for readability)
    ass_header = f"""[Script Info]
Title: Spanish Subtitles
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,{font_size},&H00FFFFFF,&H000000FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,3,45,0,2,10,10,60,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    
    # Parse SRT blocks
    blocks = re.split(r'\n\n+', content.strip())
    events = []
    
    for block in blocks:
        lines = block.strip().split('\n')
        if len(lines) >= 3:
            # Parse timestamp
            match = re.match(r'(\d{2}:\d{2}:\d{2},\d{3}) --> (\d{2}:\d{2}:\d{2},\d{3})', lines[1])
            if match:
                start = convert_to_ass_time(parse_srt_time(match.group(1)))
                end = convert_to_ass_time(parse_srt_time(match.group(2)))
                text = '\\N'.join(lines[2:])  # ASS uses \N for line breaks
                events.append(f"Dialogue: 0,{start},{end},Default,,0,0,0,,{text}")
    
    # Write ASS file
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(ass_header)
        f.write('\n'.join(events))
    
    logger.info(f"Converted to ASS: {output_path}")
    return output_path
