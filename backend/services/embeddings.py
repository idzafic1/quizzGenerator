"""
Google Gemini embeddings generation service.
"""
import google.generativeai as genai
from typing import List
import os
import numpy as np
import time


class EmbeddingService:
    """Generates embeddings using Google Gemini API."""
    
    def __init__(self):
        """Initialize Gemini client with fallback support."""
        self.primary_key = os.getenv('AI_API_KEY')
        self.fallback_key = os.getenv('AI_API_KEY_FALLBACK')
        
        if not self.primary_key:
            raise ValueError("AI_API_KEY environment variable not set")
        
        # Configure with primary key initially
        genai.configure(api_key=self.primary_key)
        self.current_key = 'primary'
        
        self.model_name = os.getenv('EMBEDDING_MODEL', 'models/text-embedding-004')
    
    def _switch_to_fallback(self):
        """Switch to fallback API key if available."""
        if self.fallback_key and self.current_key == 'primary':
            print("⚠️ Switching to fallback API key due to rate limit...")
            genai.configure(api_key=self.fallback_key)
            self.current_key = 'fallback'
            return True
        return False
    
    def generate_embedding(self, text: str, retry_count: int = 0) -> List[float]:
        """
        Generate embedding for a single text.
        
        Args:
            text: Input text
            retry_count: Number of retries attempted
            
        Returns:
            Embedding vector as list of floats
        """
        try:
            result = genai.embed_content(
                model=self.model_name,
                content=text,
                task_type="retrieval_document"
            )
            return result['embedding']
        except Exception as e:
            error_msg = str(e).lower()
            
            # Check for rate limit errors
            if ('rate limit' in error_msg or 'quota' in error_msg) and retry_count < 2:
                if self._switch_to_fallback():
                    # Retry with fallback key
                    return self.generate_embedding(text, retry_count + 1)
                else:
                    # Wait and retry with same key
                    print(f"Rate limit hit, waiting 2 seconds...")
                    time.sleep(2)
                    return self.generate_embedding(text, retry_count + 1)
            
            raise Exception(f"Embedding generation failed: {e}")
    
    def generate_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts in batch.
        
        Args:
            texts: List of input texts
            
        Returns:
            List of embedding vectors
        """
        if not texts:
            return []
        
        embeddings = []
        
        # Process in batches to avoid rate limits
        batch_size = 10
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i+batch_size]
            
            for text in batch:
                embedding = self.generate_embedding(text)
                embeddings.append(embedding)
            
            # Small delay between batches to avoid rate limits
            if i + batch_size < len(texts):
                time.sleep(0.5)
        
        return embeddings
    
    @staticmethod
    def normalize_embedding(embedding: List[float]) -> np.ndarray:
        """
        Normalize embedding to unit vector for cosine similarity.
        
        Args:
            embedding: Input embedding vector
            
        Returns:
            Normalized embedding as numpy array
        """
        emb_array = np.array(embedding, dtype=np.float32)
        norm = np.linalg.norm(emb_array)
        if norm > 0:
            return emb_array / norm
        return emb_array
