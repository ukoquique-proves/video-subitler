import json
import logging
from typing import List
from openai import OpenAI
import json_repair
from .config import Config

logger = logging.getLogger(__name__)

def translate_subtitles(
    lines: List[str],
    config: Config,
    src_language: str = "English"
) -> List[str]:
    """Translate subtitle lines to target language using LLM"""
    if not config.api_key:
        raise ValueError("API key not set. Please set OPENAI_API_KEY environment variable or config.api_key")
    
    client = OpenAI(api_key=config.api_key, base_url=config.api_base_url)
    
    # Split into chunks for better translation context
    chunk_size = 10  # lines per chunk
    translated_lines = []
    
    total_chunks = (len(lines) + chunk_size - 1) // chunk_size
    
    for i in range(0, len(lines), chunk_size):
        chunk = lines[i:i + chunk_size]
        chunk_num = i // chunk_size + 1
        logger.info(f"Translating chunk {chunk_num}/{total_chunks}")
        
        # Create translation prompt
        prompt = create_translation_prompt(chunk, src_language, config.target_language)
        
        # Call API
        response = client.chat.completions.create(
            model=config.model,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            timeout=120
        )
        
        # Parse response
        content = response.choices[0].message.content
        result = json_repair.loads(content)
        
        # Extract translations in order
        for j in range(len(chunk)):
            key = str(j + 1)
            if key in result:
                translated_lines.append(result[key].get("translation", chunk[j]))
            else:
                translated_lines.append(chunk[j])  # Fallback to original
    
    return translated_lines

def create_translation_prompt(lines: List[str], src_lang: str, target_lang: str) -> str:
    """Create translation prompt for LLM"""
    # Create JSON format example
    json_example = {}
    for i, line in enumerate(lines, 1):
        json_example[str(i)] = {"origin": line, "translation": f"translated text {i}"}
    
    json_format = json.dumps(json_example, indent=2, ensure_ascii=False)
    
    prompt = f'''## Role
You are a professional Netflix subtitle translator, fluent in both {src_lang} and {target_lang}.
Your expertise lies in accurately translating subtitles while making them natural and culturally appropriate.

## Task
Translate the following {src_lang} subtitles into {target_lang}.
1. Translate each line faithfully while preserving the meaning
2. Make the translation natural and suitable for subtitles
3. Keep translations concise (suitable for reading speed)
4. Do not add any comments or explanations

## INPUT
<subtitles>
{chr(10).join(f"{i+1}. {line}" for i, line in enumerate(lines))}
</subtitles>

## Output
Return ONLY a JSON object in this exact format:
```json
{json_format}
```

Note: Start your answer with ```json and end with ```, do not add any other text.
'''
    return prompt.strip()
