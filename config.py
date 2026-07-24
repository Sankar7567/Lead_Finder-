import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """
    Centralized configuration class for LeadEnricher AI MVP.
    """
    
    # API Keys
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
    WEB3FORMS_ACCESS_KEY = os.getenv("WEB3FORMS_ACCESS_KEY", "")
    
    # App Settings
    LANDING_PAGE_URL = os.getenv("LANDING_PAGE_URL", "https://leadenricher.ai")
    
    # SMTP Settings
    SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
    SENDER_EMAIL = os.getenv("SENDER_EMAIL", "")
    SENDER_PASSWORD = os.getenv("SENDER_PASSWORD", "")

    @classmethod
    def validate(cls):
        """Validates that essential configuration variables are set."""
        if not cls.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is missing. Please set it in the .env file.")
        
        if not cls.SENDER_EMAIL or not cls.SENDER_PASSWORD:
            print("WARNING: SMTP credentials (SENDER_EMAIL, SENDER_PASSWORD) missing. Emails will only be printed to console as drafts.")

if __name__ == "__main__":
    try:
        Config.validate()
        print("Configuration loaded successfully.")
    except Exception as e:
        print(f"Configuration Error: {e}")
