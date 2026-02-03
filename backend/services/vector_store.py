"""
FAISS vector store service for similarity search.
"""
import faiss
import numpy as np
import pickle
import os
from typing import List, Tuple
from pathlib import Path


class VectorStore:
    """FAISS-based vector store for textbook chunks."""
    
    def __init__(self, storage_dir: str = "storage/faiss_index", index_path: str = None):
        """
        Initialize vector store.
        
        Args:
            storage_dir: Directory to store FAISS index and metadata (legacy)
            index_path: Direct path to index directory (overrides storage_dir)
        """
        if index_path:
            self.storage_dir = Path(index_path)
        else:
            self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        
        self.index_path = self.storage_dir / "index.faiss"
        self.metadata_path = self.storage_dir / "metadata.pkl"
        
        self.index = None
        self.chunks_metadata = []
        self.dimension = 768  # Gemini text-embedding-004 dimension
        
        # Load existing index if available
        self.load()
    
    def create_index(self, embeddings: List[List[float]], metadata: List[dict]):
        """
        Create new FAISS index from embeddings.
        
        Args:
            embeddings: List of embedding vectors
            metadata: List of metadata dicts (must match embeddings order)
        """
        if not embeddings:
            raise ValueError("Cannot create index with empty embeddings")
        
        # Convert to numpy array and normalize for cosine similarity
        embeddings_array = np.array(embeddings, dtype=np.float32)
        
        # Normalize embeddings for cosine similarity via L2 distance
        faiss.normalize_L2(embeddings_array)
        
        # Create FAISS index (IndexFlatIP for inner product = cosine similarity after normalization)
        self.dimension = embeddings_array.shape[1]
        self.index = faiss.IndexFlatIP(self.dimension)
        
        # Add vectors to index
        self.index.add(embeddings_array)
        
        # Store metadata
        self.chunks_metadata = metadata
        
        # Save to disk
        self.save()
    
    def search(self, query_embedding: List[float], top_k: int = 5) -> List[dict]:
        """
        Search for similar chunks.
        
        Args:
            query_embedding: Query vector
            top_k: Number of results to return
            
        Returns:
            List of chunk metadata with similarity scores
        """
        if self.index is None or self.index.ntotal == 0:
            return []
        
        # Normalize query embedding
        query_array = np.array([query_embedding], dtype=np.float32)
        faiss.normalize_L2(query_array)
        
        # Search
        top_k = min(top_k, self.index.ntotal)
        distances, indices = self.index.search(query_array, top_k)
        
        # Combine with metadata
        results = []
        for idx, distance in zip(indices[0], distances[0]):
            if idx < len(self.chunks_metadata):
                result = self.chunks_metadata[idx].copy()
                result['similarity_score'] = float(distance)
                results.append(result)
        
        return results
    
    def save(self):
        """Save index and metadata to disk."""
        if self.index is not None:
            faiss.write_index(self.index, str(self.index_path))
        
        with open(self.metadata_path, 'wb') as f:
            pickle.dump(self.chunks_metadata, f)
    
    def load(self):
        """Load index and metadata from disk."""
        if self.index_path.exists():
            try:
                self.index = faiss.read_index(str(self.index_path))
                
                with open(self.metadata_path, 'rb') as f:
                    self.chunks_metadata = pickle.load(f)
                
                print(f"Loaded FAISS index with {self.index.ntotal} vectors")
            except Exception as e:
                print(f"Failed to load FAISS index: {e}")
                self.index = None
                self.chunks_metadata = []
    
    def clear(self):
        """Clear index and metadata."""
        self.index = None
        self.chunks_metadata = []
        
        # Remove files
        if self.index_path.exists():
            self.index_path.unlink()
        if self.metadata_path.exists():
            self.metadata_path.unlink()
    
    def get_stats(self) -> dict:
        """Get index statistics."""
        return {
            'total_chunks': self.index.ntotal if self.index else 0,
            'dimension': self.dimension,
            'index_size_bytes': self.index_path.stat().st_size if self.index_path.exists() else 0
        }
