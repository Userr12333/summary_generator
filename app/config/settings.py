import os
from dotenv import load_dotenv

load_dotenv()

# MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")

# if not MISTRAL_API_KEY:
#     raise ValueError("Missing MISTRAL_API_KEY in .env file.")


openai_key=os.getenv("openai_key")