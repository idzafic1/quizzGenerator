"""
Exam analysis service using Google Gemini.
"""
import google.generativeai as genai
import json
import os
import time
from typing import Optional
from prompts.exam_analysis import get_exam_analysis_prompt, get_system_prompt


class ExamAnalyzer:
    """Analyzes exam structure and style using Gemini."""
    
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
        self.current_model_index = -1  # -1 means using primary model_name
        
        self.model = genai.GenerativeModel(self.model_name)
    
    def _switch_to_fallback(self):
        """
        Switch to fallback strategy.
        Priority 1: Switch API Key (if not already switched)
        Priority 2: Switch Model (to lighter/alternative model)
        """
        # Strategy 1: Switch API Key
        if self.fallback_key and self.current_key == 'primary':
            print("⚠️ Switching to fallback API key due to rate limit...")
            genai.configure(api_key=self.fallback_key)
            self.current_key = 'fallback'
            # Re-initialize model with new key
            model_to_use = self.fallback_models[self.current_model_index] if self.current_model_index >= 0 else self.model_name
            self.model = genai.GenerativeModel(model_to_use)
            return True
            
        # Strategy 2: Switch Model (if key switch didn't help or already used)
        if self.current_model_index < len(self.fallback_models) - 1:
            self.current_model_index += 1
            new_model = self.fallback_models[self.current_model_index]
            print(f"⚠️ Switching to fallback model: {new_model}")
            self.model = genai.GenerativeModel(new_model)
            return True
            
        return False
    
    def analyze_exam(self, exam_text: str, retry_count: int = 0) -> dict:
        """
        Analyze exam text to extract style and structure.
        
        Args:
            exam_text: Full text of the exam
            retry_count: Number of retries attempted
            
        Returns:
            Dictionary containing exam style profile
            
        Raises:
            Exception: If analysis fails or returns invalid JSON
        """
        prompt = get_exam_analysis_prompt(exam_text)
        
        try:
            # Configure generation for JSON output
            generation_config = {
                'temperature': 0.3,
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
            style_profile = json.loads(content)
            
            # Validate structure
            required_keys = ['question_types', 'difficulty_distribution', 'cognitive_levels', 'style_notes']
            for key in required_keys:
                if key not in style_profile:
                    raise ValueError(f"Missing required key in analysis: {key}")
            
            return style_profile
            
        except Exception as e:
            error_msg = str(e).lower()
            
            # Check for rate limit errors
            if ('rate limit' in error_msg or 'quota' in error_msg) and retry_count < 5:
                if self._switch_to_fallback():
                    return self.analyze_exam(exam_text, retry_count + 1)
                else:
                    print(f"Rate limit hit, waiting 2 seconds...")
                    time.sleep(2)
                    return self.analyze_exam(exam_text, retry_count + 1)
            
            # If JSON parsing failed, try to extract JSON from response
            if isinstance(e, json.JSONDecodeError) and retry_count == 0:
                raise Exception(f"Failed to parse Gemini response as JSON. Response: {content[:200]}")
            
            raise Exception(f"Exam analysis failed: {e}")
    
    def save_style_profile(self, style_profile: dict, output_path: str = "storage/exam_style.json"):
        """
        Save exam style profile to JSON file.
        
        Args:
            style_profile: Style profile dictionary
            output_path: Path to save JSON file
        """
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(style_profile, f, indent=2)
    
    @staticmethod
    def load_style_profile(input_path: str = "storage/exam_style.json") -> Optional[dict]:
        """
        Load exam style profile from JSON file.
        
        Args:
            input_path: Path to JSON file
            
        Returns:
            Style profile dictionary or None if file doesn't exist
        """
        if not os.path.exists(input_path):
            return None
        
        try:
            with open(input_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Failed to load style profile: {e}")
            return None
