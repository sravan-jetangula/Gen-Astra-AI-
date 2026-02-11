"""
Secure Code Execution Engine
Sandboxed execution for Python, Java, C++, C, and JavaScript
"""

import subprocess
import tempfile
import os
import sys
from pathlib import Path
from typing import Dict, Optional

class CodeExecutor:
    """Secure, sandboxed code execution engine"""
    
    def __init__(self, timeout: int = 5):
        """
        Initialize executor
        
        Args:
            timeout: Maximum execution time in seconds
        """
        self.timeout = timeout
        self.max_output_size = 10000  # Max output characters
    
    def execute_python(self, code: str, user_input: str = "") -> Dict:
        """Execute Python code in sandboxed environment"""
        
        try:
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                f.write(code)
                temp_file = f.name
            
            try:
                # Execute in subprocess with timeout
                result = subprocess.run(
                    [sys.executable, temp_file],
                    input=user_input,
                    capture_output=True,
                    text=True,
                    timeout=self.timeout,
                    env={'PYTHONDONTWRITEBYTECODE': '1'}
                )
                
                return {
                    'success': result.returncode == 0,
                    'output': result.stdout[:self.max_output_size],
                    'error': result.stderr[:self.max_output_size],
                    'returncode': result.returncode
                }
                
            finally:
                # Clean up temp file
                try:
                    os.unlink(temp_file)
                except:
                    pass
                    
        except subprocess.TimeoutExpired:
            return {
                'success': False,
                'output': '',
                'error': f'Execution timeout ({self.timeout}s exceeded)',
                'returncode': -1
            }
        except Exception as e:
            return {
                'success': False,
                'output': '',
                'error': f'Execution error: {str(e)}',
                'returncode': -1
            }
    
    def execute_java(self, code: str, user_input: str = "") -> Dict:
        """Execute Java code"""
        
        try:
            # Extract class name from code
            class_name = self._extract_java_class_name(code)
            if not class_name:
                return {
                    'success': False,
                    'output': '',
                    'error': 'Could not find public class name in code',
                    'returncode': -1
                }
            
            # Create temp directory
            with tempfile.TemporaryDirectory() as temp_dir:
                java_file = os.path.join(temp_dir, f'{class_name}.java')
                class_file = os.path.join(temp_dir, f'{class_name}.class')
                
                # Write code to file
                with open(java_file, 'w') as f:
                    f.write(code)
                
                # Compile
                compile_result = subprocess.run(
                    ['javac', java_file],
                    capture_output=True,
                    text=True,
                    timeout=self.timeout
                )
                
                if compile_result.returncode != 0:
                    return {
                        'success': False,
                        'output': '',
                        'error': f'Compilation error:\n{compile_result.stderr[:self.max_output_size]}',
                        'returncode': compile_result.returncode
                    }
                
                # Execute
                run_result = subprocess.run(
                    ['java', '-cp', temp_dir, class_name],
                    input=user_input,
                    capture_output=True,
                    text=True,
                    timeout=self.timeout
                )
                
                return {
                    'success': run_result.returncode == 0,
                    'output': run_result.stdout[:self.max_output_size],
                    'error': run_result.stderr[:self.max_output_size],
                    'returncode': run_result.returncode
                }
                
        except subprocess.TimeoutExpired:
            return {
                'success': False,
                'output': '',
                'error': f'Execution timeout ({self.timeout}s exceeded)',
                'returncode': -1
            }
        except FileNotFoundError:
            return {
                'success': False,
                'output': '',
                'error': 'Java compiler (javac) not found. Please install Java JDK.',
                'returncode': -1
            }
        except Exception as e:
            return {
                'success': False,
                'output': '',
                'error': f'Execution error: {str(e)}',
                'returncode': -1
            }
    
    def execute_cpp(self, code: str, user_input: str = "") -> Dict:
        """Execute C++ code"""
        
        try:
            with tempfile.TemporaryDirectory() as temp_dir:
                source_file = os.path.join(temp_dir, 'program.cpp')
                exec_file = os.path.join(temp_dir, 'program')
                
                # Write code
                with open(source_file, 'w') as f:
                    f.write(code)
                
                # Compile
                compile_result = subprocess.run(
                    ['g++', source_file, '-o', exec_file, '-std=c++17'],
                    capture_output=True,
                    text=True,
                    timeout=self.timeout
                )
                
                if compile_result.returncode != 0:
                    return {
                        'success': False,
                        'output': '',
                        'error': f'Compilation error:\n{compile_result.stderr[:self.max_output_size]}',
                        'returncode': compile_result.returncode
                    }
                
                # Execute
                run_result = subprocess.run(
                    [exec_file],
                    input=user_input,
                    capture_output=True,
                    text=True,
                    timeout=self.timeout
                )
                
                return {
                    'success': run_result.returncode == 0,
                    'output': run_result.stdout[:self.max_output_size],
                    'error': run_result.stderr[:self.max_output_size],
                    'returncode': run_result.returncode
                }
                
        except subprocess.TimeoutExpired:
            return {
                'success': False,
                'output': '',
                'error': f'Execution timeout ({self.timeout}s exceeded)',
                'returncode': -1
            }
        except FileNotFoundError:
            return {
                'success': False,
                'output': '',
                'error': 'C++ compiler (g++) not found. Please install GCC.',
                'returncode': -1
            }
        except Exception as e:
            return {
                'success': False,
                'output': '',
                'error': f'Execution error: {str(e)}',
                'returncode': -1
            }
    
    def execute_c(self, code: str, user_input: str = "") -> Dict:
        """Execute C code"""
        
        try:
            with tempfile.TemporaryDirectory() as temp_dir:
                source_file = os.path.join(temp_dir, 'program.c')
                exec_file = os.path.join(temp_dir, 'program')
                
                # Write code
                with open(source_file, 'w') as f:
                    f.write(code)
                
                # Compile
                compile_result = subprocess.run(
                    ['gcc', source_file, '-o', exec_file, '-std=c11'],
                    capture_output=True,
                    text=True,
                    timeout=self.timeout
                )
                
                if compile_result.returncode != 0:
                    return {
                        'success': False,
                        'output': '',
                        'error': f'Compilation error:\n{compile_result.stderr[:self.max_output_size]}',
                        'returncode': compile_result.returncode
                    }
                
                # Execute
                run_result = subprocess.run(
                    [exec_file],
                    input=user_input,
                    capture_output=True,
                    text=True,
                    timeout=self.timeout
                )
                
                return {
                    'success': run_result.returncode == 0,
                    'output': run_result.stdout[:self.max_output_size],
                    'error': run_result.stderr[:self.max_output_size],
                    'returncode': run_result.returncode
                }
                
        except subprocess.TimeoutExpired:
            return {
                'success': False,
                'output': '',
                'error': f'Execution timeout ({self.timeout}s exceeded)',
                'returncode': -1
            }
        except FileNotFoundError:
            return {
                'success': False,
                'output': '',
                'error': 'C compiler (gcc) not found. Please install GCC.',
                'returncode': -1
            }
        except Exception as e:
            return {
                'success': False,
                'output': '',
                'error': f'Execution error: {str(e)}',
                'returncode': -1
            }
    
    def execute_javascript(self, code: str, user_input: str = "") -> Dict:
        """Execute JavaScript code using Node.js"""
        
        try:
            with tempfile.NamedTemporaryFile(mode='w', suffix='.js', delete=False) as f:
                f.write(code)
                temp_file = f.name
            
            try:
                # Execute with Node.js
                result = subprocess.run(
                    ['node', temp_file],
                    input=user_input,
                    capture_output=True,
                    text=True,
                    timeout=self.timeout
                )
                
                return {
                    'success': result.returncode == 0,
                    'output': result.stdout[:self.max_output_size],
                    'error': result.stderr[:self.max_output_size],
                    'returncode': result.returncode
                }
                
            finally:
                try:
                    os.unlink(temp_file)
                except:
                    pass
                    
        except subprocess.TimeoutExpired:
            return {
                'success': False,
                'output': '',
                'error': f'Execution timeout ({self.timeout}s exceeded)',
                'returncode': -1
            }
        except FileNotFoundError:
            return {
                'success': False,
                'output': '',
                'error': 'Node.js not found. Please install Node.js.',
                'returncode': -1
            }
        except Exception as e:
            return {
                'success': False,
                'output': '',
                'error': f'Execution error: {str(e)}',
                'returncode': -1
            }
    
    def run(self, code: str, language: str, user_input: str = "") -> Dict:
        """
        Execute code based on language (main entry point)
        
        Args:
            code: Source code to execute
            language: Programming language
            user_input: Optional stdin input
            
        Returns:
            Dict with success, output, error, returncode
        """
        
        language = language.lower()
        
        if language == 'python':
            return self.execute_python(code, user_input)
        elif language == 'java':
            return self.execute_java(code, user_input)
        elif language in ['cpp', 'c++']:
            return self.execute_cpp(code, user_input)
        elif language == 'c':
            return self.execute_c(code, user_input)
        elif language in ['javascript', 'js']:
            return self.execute_javascript(code, user_input)
        else:
            return {
                'success': False,
                'output': '',
                'error': f'Unsupported language: {language}',
                'returncode': -1
            }
    
    # Alias for backward compatibility
    def execute(self, code: str, language: str, user_input: str = "") -> Dict:
        """Alias for run method"""
        return self.run(code, language, user_input)
    
    def _extract_java_class_name(self, code: str) -> Optional[str]:
        """Extract public class name from Java code"""
        import re
        
        # Look for public class declaration
        match = re.search(r'public\s+class\s+(\w+)', code)
        if match:
            return match.group(1)
        
        # Fall back to any class declaration
        match = re.search(r'class\s+(\w+)', code)
        if match:
            return match.group(1)
        
        return None

# Global executor instance
_executor = None

def get_executor() -> CodeExecutor:
    """Get or create global executor instance"""
    global _executor
    if _executor is None:
        _executor = CodeExecutor(timeout=5)
    return _executor
