"""
Agent configuration settings for DATASAGE
"""
import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

class AgentConfig:
    """Configuration class for the DATASAGE agent"""
    
    # OpenAI Configuration
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
    
    # Database Configuration
    DATABASE_URL: Optional[str] = os.getenv("DATABASE_URL")
    
    # Agent Configuration
    MAX_ITERATIONS: int = 5
    CONFIDENCE_THRESHOLD: float = 0.7
    MAX_TOKENS: int = 2000
    TEMPERATURE: float = 0.1
    
    # File Storage
    DATA_DIR: str = "data"
    MAX_FILE_SIZE: int = 50 * 1024 * 1024  # 50MB
    
    # Visualization Settings
    DEFAULT_FIGURE_SIZE: tuple = (10, 6)
    DEFAULT_STYLE: str = "seaborn-v0_8"
    
    @classmethod
    def validate_config(cls) -> bool:
        """Validate that required configuration is present"""
        if not cls.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is required in environment variables")
        return True
