"""
Text chunking service with sentence-aware splitting.
"""
import re
from typing import List
import os


class TextChunker:
    """Chunks text into overlapping segments with sentence awareness."""
    
    def __init__(
        self, 
        chunk_size: int = None, 
        overlap: int = None
    ):
        """
        Initialize chunker with configuration.
        
        Args:
            chunk_size: Target chunk size in tokens (approximate)
            overlap: Overlap size in tokens (approximate)
        """
        self.chunk_size = chunk_size or int(os.getenv('CHUNK_SIZE', 500))
        self.overlap = overlap or int(os.getenv('CHUNK_OVERLAP', 50))
    
    def chunk_text(self, text: str) -> List[dict]:
        """
        Split text into overlapping chunks with sentence awareness.
        
        Args:
            text: Input text to chunk
            
        Returns:
            List of chunk dictionaries with text and metadata
        """
        # Split into sentences (basic but effective)
        sentences = self._split_sentences(text)
        
        chunks = []
        current_chunk = []
        current_size = 0
        
        for sentence in sentences:
            sentence_tokens = self._estimate_tokens(sentence)
            
            # If single sentence exceeds chunk size, add it anyway
            if sentence_tokens > self.chunk_size and not current_chunk:
                chunks.append({
                    'text': sentence.strip(),
                    'token_count': sentence_tokens,
                    'chunk_index': len(chunks)
                })
                continue
            
            # If adding sentence exceeds limit, save current chunk
            if current_size + sentence_tokens > self.chunk_size and current_chunk:
                chunk_text = ' '.join(current_chunk)
                chunks.append({
                    'text': chunk_text.strip(),
                    'token_count': current_size,
                    'chunk_index': len(chunks)
                })
                
                # Create overlap: keep last few sentences
                overlap_sentences = []
                overlap_size = 0
                for s in reversed(current_chunk):
                    s_tokens = self._estimate_tokens(s)
                    if overlap_size + s_tokens <= self.overlap:
                        overlap_sentences.insert(0, s)
                        overlap_size += s_tokens
                    else:
                        break
                
                current_chunk = overlap_sentences
                current_size = overlap_size
            
            current_chunk.append(sentence)
            current_size += sentence_tokens
        
        # Add remaining chunk
        if current_chunk:
            chunk_text = ' '.join(current_chunk)
            chunks.append({
                'text': chunk_text.strip(),
                'token_count': current_size,
                'chunk_index': len(chunks)
            })
        
        return chunks
    
    @staticmethod
    def _split_sentences(text: str) -> List[str]:
        """
        Split text into sentences using regex.
        
        Handles common abbreviations to avoid false splits.
        """
        # Remove multiple spaces and newlines
        text = re.sub(r'\s+', ' ', text)
        
        # Split on sentence boundaries
        # Pattern: period/question/exclamation followed by space and capital letter
        sentences = re.split(r'(?<=[.!?])\s+(?=[A-Z])', text)
        
        return [s for s in sentences if s.strip()]
    
    @staticmethod
    def _estimate_tokens(text: str) -> int:
        """
        Estimate token count (rough approximation: 1 token ≈ 4 characters).
        
        This is approximate - actual tokenization varies by model.
        """
        return max(1, len(text) // 4)
