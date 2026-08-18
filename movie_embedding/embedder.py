import llama_cpp
import numpy as np

class Embedder:
    def __init__(self, model_path: str):
        self.model = llama_cpp.Llama(
            model_path=model_path,
            embedding=True,
            n_ctx=512,
            n_threads=8,
            verbose=False
        )
    
    def embed(self, texts: list[str]) -> list[list[float]]:
        vectors = []
        for text in texts:
            if not text or len(text.strip()) < 5:
                vectors.append([0.0] * 1024)  # fallback
                continue
            emb = self.model.embed(f"passage: {text}")
            vectors.append(emb)
        return vectors
    
    def embed_query(self, query: str) -> list[float]:
        return self.model.embed(f"query: {query}")