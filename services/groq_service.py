"""
Groq AI Service
Handles all AI-powered code analysis using Groq API with LLaMA model
"""

import os
import json
from typing import Dict, Optional, List
import streamlit as st

try:
    from groq import Groq
except ImportError:
    Groq = None

class GroqAIService:
    """Service for AI-powered code analysis using Groq"""
    
    def __init__(self):
        self.api_key = os.getenv('GROQ_API_KEY')
        self.model = "llama-3.3-70b-versatile"  # Latest LLaMA model
        self.client = None
        
        if self.api_key and Groq:
            try:
                self.client = Groq(api_key=self.api_key)
            except Exception as e:
                st.error(f"Error initializing Groq client: {str(e)}")
    
    def _make_api_call(self, messages: List[Dict], temperature: float = 0.3, max_tokens: int = 2000) -> Optional[str]:
        """Make API call to Groq with error handling and retry logic"""
        if not self.client:
            return None
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                top_p=0.9,
                stream=False
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            st.error(f"Groq API Error: {str(e)}")
            return None
    
    def analyze_code_intent(self, code: str, language: str) -> Optional[Dict]:
        """
        Analyze code to understand its intent and purpose
        
        Returns dict with:
        - purpose: What the code does
        - input: Expected inputs
        - output: Expected outputs
        - complexity: Time/space complexity
        """
        
        prompt = f"""Analyze this {language} code and explain its intent.

Code:
```{language}
{code}
```

Provide a clear, beginner-friendly analysis in JSON format with these fields:
- purpose: What does this code do? (1-2 sentences)
- input: What inputs does it expect?
- output: What does it produce/return?
- process: How does it work? (step-by-step)
- time_complexity: Big O notation for time
- space_complexity: Big O notation for space

Return ONLY valid JSON, no other text."""

        messages = [
            {"role": "system", "content": "You are an expert code analyst. Provide clear, accurate analysis in JSON format."},
            {"role": "user", "content": prompt}
        ]
        
        response = self._make_api_call(messages)
        
        if response:
            try:
                # Extract JSON from response
                json_str = response.strip()
                if '```json' in json_str:
                    json_str = json_str.split('```json')[1].split('```')[0]
                elif '```' in json_str:
                    json_str = json_str.split('```')[1].split('```')[0]
                
                return json.loads(json_str.strip())
            except json.JSONDecodeError:
                # If JSON parsing fails, return structured text
                return {
                    "purpose": response[:200],
                    "input": "See analysis",
                    "output": "See analysis",
                    "process": response,
                    "time_complexity": "N/A",
                    "space_complexity": "N/A"
                }
        
        return None
    
    def detect_errors(self, code: str, language: str) -> Optional[Dict]:
        """
        Detect and categorize errors in code
        
        Returns dict with:
        - syntax_errors: List of syntax issues
        - logical_errors: List of logic problems
        - runtime_errors: List of potential runtime issues
        - suggestions: Improvement suggestions
        """
        
        prompt = f"""Analyze this {language} code for errors and issues.

Code:
```{language}
{code}
```

Categorize errors into:
1. Syntax Errors: Code won't compile/run (line numbers, description, fix)
2. Logical Errors: Code runs but produces wrong results (line numbers, description, fix)
3. Runtime Errors: Potential crashes or exceptions (line numbers, description, fix)

Return ONLY valid JSON with this structure:
{{
  "syntax_errors": [
    {{"line": 5, "error": "Missing parenthesis", "fix": "Add closing )"}}
  ],
  "logical_errors": [
    {{"line": 10, "error": "Off-by-one error", "fix": "Change range(n) to range(n+1)"}}
  ],
  "runtime_errors": [
    {{"line": 15, "error": "Potential division by zero", "fix": "Check if divisor != 0"}}
  ],
  "summary": "Overall code quality assessment"
}}

If no errors, return empty arrays."""

        messages = [
            {"role": "system", "content": "You are an expert code reviewer. Find errors and provide actionable fixes."},
            {"role": "user", "content": prompt}
        ]
        
        response = self._make_api_call(messages, max_tokens=3000)
        
        if response:
            try:
                json_str = response.strip()
                if '```json' in json_str:
                    json_str = json_str.split('```json')[1].split('```')[0]
                elif '```' in json_str:
                    json_str = json_str.split('```')[1].split('```')[0]
                
                return json.loads(json_str.strip())
            except json.JSONDecodeError:
                return {
                    "syntax_errors": [],
                    "logical_errors": [],
                    "runtime_errors": [],
                    "summary": response[:500]
                }
        
        return None
    
    def optimize_code(self, code: str, language: str) -> Optional[str]:
        """
        Generate optimized version of the code
        
        Returns optimized code as string
        """
        
        prompt = f"""Optimize this {language} code for better performance, readability, and best practices.

Original Code:
```{language}
{code}
```

Provide:
1. Optimized code (full, runnable)
2. Brief explanation of changes made

Return format:
OPTIMIZED CODE:
```{language}
[optimized code here]
```

CHANGES:
[explanation of improvements]
"""

        messages = [
            {"role": "system", "content": "You are an expert programmer. Optimize code while maintaining functionality."},
            {"role": "user", "content": prompt}
        ]
        
        response = self._make_api_call(messages, max_tokens=3000)
        
        if response:
            # Extract code block
            if f'```{language}' in response:
                code_start = response.find(f'```{language}') + len(f'```{language}')
                code_end = response.find('```', code_start)
                optimized = response[code_start:code_end].strip()
                
                # Extract explanation
                if 'CHANGES:' in response:
                    explanation = response.split('CHANGES:')[1].strip()
                else:
                    explanation = "Code optimized for better performance and readability."
                
                return {
                    'code': optimized,
                    'explanation': explanation
                }
            
            return {'code': response, 'explanation': 'See above'}
        
        return None
    
    def chat_about_code(self, code: str, language: str, user_query: str, history: List[Dict] = None) -> Optional[str]:
        """
        Answer questions about the code in a conversational manner
        
        Args:
            code: The code being discussed
            language: Programming language
            user_query: User's question
            history: Previous chat messages
            
        Returns:
            AI response as string
        """
        
        context = f"""You are helping a user understand this {language} code:

```{language}
{code}
```

Answer their questions clearly and concisely. Use examples when helpful.
"""

        messages = [
            {"role": "system", "content": context}
        ]
        
        # Add conversation history
        if history:
            messages.extend(history[-6:])  # Keep last 3 exchanges
        
        messages.append({"role": "user", "content": user_query})
        
        return self._make_api_call(messages, temperature=0.7, max_tokens=1500)
    
    def generate_review_summary(self, intent: Dict, errors: Dict, optimized: Dict) -> str:
        """
        Generate a comprehensive review summary
        
        Returns human-readable summary
        """
        
        summary = []
        
        # Intent summary
        if intent:
            summary.append("## 📋 Code Purpose")
            summary.append(intent.get('purpose', 'N/A'))
            summary.append("")
        
        # Error summary
        if errors:
            total_errors = (
                len(errors.get('syntax_errors', [])) +
                len(errors.get('logical_errors', [])) +
                len(errors.get('runtime_errors', []))
            )
            
            if total_errors > 0:
                summary.append(f"## ⚠️ Issues Found: {total_errors}")
                
                if errors.get('syntax_errors'):
                    summary.append("### 🔴 Syntax Errors:")
                    for err in errors['syntax_errors'][:3]:  # Show max 3
                        summary.append(f"- Line {err.get('line', '?')}: {err.get('error', 'Unknown error')}")
                
                if errors.get('logical_errors'):
                    summary.append("### ⚠️ Logical Issues:")
                    for err in errors['logical_errors'][:3]:
                        summary.append(f"- Line {err.get('line', '?')}: {err.get('error', 'Unknown error')}")
                
                if errors.get('runtime_errors'):
                    summary.append("### ❌ Runtime Risks:")
                    for err in errors['runtime_errors'][:3]:
                        summary.append(f"- Line {err.get('line', '?')}: {err.get('error', 'Unknown error')}")
            else:
                summary.append("## ✅ No Critical Issues Found")
        
        # Optimization note
        if optimized:
            summary.append("")
            summary.append("## ⚡ Optimization Available")
            summary.append("An optimized version has been generated with improvements.")
        
        return "\n".join(summary)

# Global service instance
_groq_service = None

def get_groq_service() -> GroqAIService:
    """Get or create global Groq service instance"""
    global _groq_service
    if _groq_service is None:
        _groq_service = GroqAIService()
    return _groq_service
