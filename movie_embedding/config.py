import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

class Settings:
    # Пути
    MD_DIR = BASE_DIR / "data" / "md"
    
    # Модель эмбеддингов
    EMBED_MODEL_PATH = r"C:\Users\Ernie\Desktop\prog\llama\llama-b10154-bin-win-vulkan-x64\models\multilingual-e5-large-f16.gguf"
    EMBED_DIM = 1024
    
    # Milvus
    MILVUS_URI = "./milvus_movies.db"
    COLLECTION_NAME = "movies"
    
    # LLM
    LLAMA_API_URL = "http://127.0.0.1:10000/v1/chat/completions"
    API_KEY = "12345"
    MODEL_NAME = "gemma-4-12b-it-UD-Q6_K_XL"
    
    # Параметры
    SAMPLE_SIZE = 100
    TOP_K = 5

settings = Settings()