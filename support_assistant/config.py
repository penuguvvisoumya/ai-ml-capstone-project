import os

MOCK_LLM = os.getenv("MOCK_LLM", "1") != "0"
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")