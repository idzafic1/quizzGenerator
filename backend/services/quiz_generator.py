"""
Quiz generation service using RAG with Google Gemini.
"""
import google.generativeai as genai
import json
import os
import time
from typing import List, Optional
from prompts.quiz_generation import get_quiz_generation_prompt, get_system_prompt


class QuizGenerator:
    """Generates quiz questions using RAG with Gemini."""
    
    def __init__(self):
        """Initialize Gemini client with fallback support."""
        self.primary_key = os.getenv('AI_API_KEY')
        self.fallback_key = os.getenv('AI_API_KEY_FALLBACK')
        
        if not self.primary_key:
            raise ValueError("AI_API_KEY environment variable not set")
        
        # Configure with primary key initially
        genai.configure(api_key=self.primary_key)
        self.current_key = 'primary'
        
        self.model_name = os.getenv('CHAT_MODEL', 'gemini-2.0-flash')
        self.fallback_models = [
            'gemini-2.0-flash-lite',
            'gemini-flash-latest',
            'gemini-2.0-flash-exp'
        ]
        self.current_model_index = -1
        
        self.model = genai.GenerativeModel(self.model_name)
    
    def _switch_to_fallback(self):
        """
        Switch to fallback strategy.
        Priority 1: Switch API Key
        Priority 2: Switch Model
        """
        # Strategy 1: Switch API Key
        if self.fallback_key and self.current_key == 'primary':
            print("⚠️ Switching to fallback API key due to rate limit...")
            genai.configure(api_key=self.fallback_key)
            self.current_key = 'fallback'
            # Re-initialize model
            model_to_use = self.fallback_models[self.current_model_index] if self.current_model_index >= 0 else self.model_name
            self.model = genai.GenerativeModel(model_to_use)
            return True
            
        # Strategy 2: Switch Model
        if self.current_model_index < len(self.fallback_models) - 1:
            self.current_model_index += 1
            new_model = self.fallback_models[self.current_model_index]
            print(f"⚠️ Switching to fallback model: {new_model}")
            self.model = genai.GenerativeModel(new_model)
            return True
            
        return False
    
    def generate_quiz(
        self,
        retrieved_chunks: List[dict],
        exam_style: Optional[dict] = None,
        num_questions: int = 5,
        difficulty: Optional[str] = None,
        question_type: Optional[str] = None,
        retry_count: int = 0
    ) -> List[dict]:
        """
        Generate quiz questions using retrieved textbook chunks.
        
        Args:
            retrieved_chunks: Relevant chunks from vector search
            exam_style: Exam style profile (optional)
            num_questions: Number of questions to generate
            difficulty: Target difficulty (easy/medium/hard)
            question_type: Target question type
            retry_count: Number of retries attempted
            
        Returns:
            List of question dictionaries
            
        Raises:
            Exception: If generation fails
        """
        if not retrieved_chunks:
            raise ValueError("No textbook material available. Please upload textbook first.")
        
        prompt = get_quiz_generation_prompt(
            retrieved_chunks=retrieved_chunks,
            exam_style=exam_style,
            num_questions=num_questions,
            difficulty=difficulty,
            question_type=question_type
        )
        
        try:
            # Configure generation for creative but focused output
            generation_config = {
                'temperature': 0.7,
                'candidate_count': 1,
            }
            
            response = self.model.generate_content(
                prompt,
                generation_config=generation_config
            )
            
            content = response.text
            
            # Clean up markdown code blocks if present
            if '```json' in content:
                content = content.split('```json')[1].split('```')[0].strip()
            elif '```' in content:
                content = content.split('```')[1].split('```')[0].strip()
            
            # Parse JSON response
            parsed = json.loads(content)
            
            # Handle both direct array and wrapped object responses
            if isinstance(parsed, list):
                questions = parsed
            elif isinstance(parsed, dict) and 'questions' in parsed:
                questions = parsed['questions']
            elif isinstance(parsed, dict):
                # Try to find the first array value
                for value in parsed.values():
                    if isinstance(value, list):
                        questions = value
                        break
                else:
                    raise ValueError("No question array found in response")
            else:
                raise ValueError("Unexpected response format")
            
            # Validate questions
            for q in questions:
                required_fields = ['question', 'type', 'difficulty', 'correct_answer', 'explanation']
                for field in required_fields:
                    if field not in q:
                        raise ValueError(f"Missing required field in question: {field}")
            
            return questions
            
        except Exception as e:
            error_msg = str(e).lower()
            
            # Check for rate limit errors
            if ('rate limit' in error_msg or 'quota' in error_msg) and retry_count < 5:
                if self._switch_to_fallback():
                    return self.generate_quiz(
                        retrieved_chunks, exam_style, num_questions, 
                        difficulty, question_type, retry_count + 1
                    )
                else:
                    print(f"Rate limit hit, waiting 2 seconds...")
                    time.sleep(2)
                    return self.generate_quiz(
                        retrieved_chunks, exam_style, num_questions,
                        difficulty, question_type, retry_count + 1
                    )
            
            # If JSON parsing failed, provide more context
            if isinstance(e, json.JSONDecodeError) and retry_count == 0:
                raise Exception(f"Failed to parse Gemini response as JSON. Response: {content[:200]}")
            
            raise Exception(f"Quiz generation failed: {e}")
    
    def generate_single_question(
        self,
        retrieved_chunks: List[dict],
        exam_style: Optional[dict] = None,
        difficulty: Optional[str] = None,
        question_type: Optional[str] = None
    ) -> dict:
        """
        Generate a single question (useful for regeneration).
        
        Args:
            retrieved_chunks: Relevant chunks from vector search
            exam_style: Exam style profile (optional)
            difficulty: Target difficulty
            question_type: Target question type
            
        Returns:
            Single question dictionary
        """
        questions = self.generate_quiz(
            retrieved_chunks=retrieved_chunks,
            exam_style=exam_style,
            num_questions=1,
            difficulty=difficulty,
            question_type=question_type
        )
        
        return questions[0] if questions else None
