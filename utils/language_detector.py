"""
Language Detection Utility
Auto-detects programming language from file extension or content
"""

import re

# File extension to language mapping
EXTENSION_MAP = {
    '.py': 'python',
    '.java': 'java',
    '.c': 'c',
    '.cpp': 'cpp',
    '.cc': 'cpp',
    '.cxx': 'cpp',
    '.js': 'javascript',
    '.jsx': 'javascript',
    '.ts': 'typescript',
    '.txt': 'text',
    '.md': 'markdown'
}

# Language detection patterns
LANGUAGE_PATTERNS = {
    'python': [
        r'^\s*def\s+\w+\s*\(',
        r'^\s*class\s+\w+',
        r'^\s*import\s+\w+',
        r'^\s*from\s+\w+\s+import',
        r'print\s*\('
    ],
    'java': [
        r'^\s*public\s+class',
        r'^\s*private\s+class',
        r'^\s*public\s+static\s+void\s+main',
        r'System\.out\.println',
        r'^\s*import\s+java\.'
    ],
    'c': [
        r'#include\s*<stdio\.h>',
        r'#include\s*<stdlib\.h>',
        r'^\s*int\s+main\s*\(',
        r'printf\s*\(',
        r'scanf\s*\('
    ],
    'cpp': [
        r'#include\s*<iostream>',
        r'#include\s*<vector>',
        r'std::cout',
        r'std::cin',
        r'^\s*using\s+namespace\s+std'
    ],
    'javascript': [
        r'^\s*function\s+\w+',
        r'^\s*const\s+\w+\s*=',
        r'^\s*let\s+\w+\s*=',
        r'console\.log',
        r'^\s*var\s+\w+\s*='
    ]
}

def detect_language_from_extension(filename: str) -> str:
    """
    Detect programming language from file extension
    
    Args:
        filename: Name of the file with extension
        
    Returns:
        Detected language name or 'unknown'
    """
    if not filename:
        return 'unknown'
    
    # Get extension
    ext = None
    if '.' in filename:
        ext = '.' + filename.split('.')[-1].lower()
    
    return EXTENSION_MAP.get(ext, 'unknown')

def detect_language_from_content(code: str) -> str:
    """
    Detect programming language from code content using pattern matching
    
    Args:
        code: Source code content
        
    Returns:
        Most likely language name or 'unknown'
    """
    if not code:
        return 'unknown'
    
    scores = {lang: 0 for lang in LANGUAGE_PATTERNS}
    
    # Score each language based on pattern matches
    for lang, patterns in LANGUAGE_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, code, re.MULTILINE):
                scores[lang] += 1
    
    # Return language with highest score
    if max(scores.values()) > 0:
        return max(scores, key=scores.get)
    
    return 'unknown'

def detect_language(filename: str = None, code: str = None) -> str:
    """
    Detect programming language from filename and/or code content
    
    Args:
        filename: Optional filename with extension
        code: Optional source code content
        
    Returns:
        Detected language name
    """
    # Try filename first (most reliable)
    if filename:
        lang = detect_language_from_extension(filename)
        if lang != 'unknown':
            return lang
    
    # Fall back to content analysis
    if code:
        lang = detect_language_from_content(code)
        if lang != 'unknown':
            return lang
    
    return 'python'  # Default to Python if unable to detect

def get_language_display_name(lang: str) -> str:
    """Get display name for language"""
    display_names = {
        'python': 'Python',
        'java': 'Java',
        'c': 'C',
        'cpp': 'C++',
        'javascript': 'JavaScript',
        'typescript': 'TypeScript',
        'text': 'Plain Text',
        'markdown': 'Markdown',
        'unknown': 'Unknown'
    }
    return display_names.get(lang, lang.title())

def get_language_icon(lang: str) -> str:
    """Get emoji icon for language"""
    icons = {
        'python': '🐍',
        'java': '☕',
        'c': '⚙️',
        'cpp': '⚙️',
        'javascript': '🟨',
        'typescript': '🔷',
        'text': '📝',
        'markdown': '📄',
        'unknown': '❓'
    }
    return icons.get(lang, '📄')

def validate_file_extension(filename: str) -> bool:
    """Check if file extension is supported"""
    if not filename:
        return False
    
    ext = '.' + filename.split('.')[-1].lower() if '.' in filename else ''
    return ext in EXTENSION_MAP

def get_supported_extensions() -> list:
    """Get list of supported file extensions"""
    return list(EXTENSION_MAP.keys())
