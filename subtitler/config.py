import os
from dataclasses import dataclass
from typing import Optional

@dataclass
class Config:
    """Configuration settings"""
    # API settings
    api_key: str = ""  # Set your OpenAI API key here or use env var
    api_base_url: str = "https://api.openai.com/v1"
    model: str = "gpt-4o"
    
    # Language settings
    source_language: str = "en"  # Will be auto-detected
    target_language: str = "Spanish"
    
    # Whisper settings
    whisper_model: str = "large-v3-turbo"
    whisper_language: Optional[str] = None  # None = auto-detect
    
    # Output settings
    output_dir: str = "output"
    
    # Subtitle settings
    max_line_length: int = 75
    
    def __post_init__(self):
        if not self.api_key:
            self.api_key = os.environ.get("OPENAI_API_KEY", "")
