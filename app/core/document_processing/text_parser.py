"""
Plain Text Parser
"""

from typing import Dict
from pathlib import Path
from app.utils.logger import logger


class TextParser:
    """Parse plain text files"""
    
    def __init__(self):
        self.supported_extensions = ['.txt', '.text', '.log', '.md', '.json', '.csv']
    
    async def parse(self, file_path: str) -> Dict[str, any]:
        """
        Parse text file and extract content
        
        Args:
            file_path: Path to text file
            
        Returns:
            Dict with extracted content and metadata
        """
        try:
            path = Path(file_path)
            
            if not path.exists():
                raise FileNotFoundError(f"Text file not found: {file_path}")
            
            # Try different encodings
            encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
            text = None
            used_encoding = None
            
            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as file:
                        text = file.read()
                        used_encoding = encoding
                        break
                except UnicodeDecodeError:
                    continue
            
            if text is None:
                raise ValueError("Could not decode file with any supported encoding")
            
            # Calculate statistics
            lines = text.split('\n')
            
            metadata = {
                'encoding': used_encoding,
                'file_size': path.stat().st_size,
                'line_count': len(lines),
                'extension': path.suffix
            }
            
            return {
                'success': True,
                'text': text,
                'metadata': metadata,
                'char_count': len(text),
                'word_count': len(text.split()),
                'line_count': len(lines)
            }
            
        except Exception as e:
            logger.error(f"Error parsing text file: {e}")
            return {
                'success': False,
                'error': str(e),
                'text': '',
                'metadata': {}
            }
    
    async def parse_string(self, text: str) -> Dict[str, any]:
        """
        Parse text string directly (for pasted content)
        
        Args:
            text: Text string
            
        Returns:
            Dict with content and metadata
        """
        try:
            lines = text.split('\n')
            
            metadata = {
                'source': 'direct_input',
                'line_count': len(lines)
            }
            
            return {
                'success': True,
                'text': text,
                'metadata': metadata,
                'char_count': len(text),
                'word_count': len(text.split()),
                'line_count': len(lines)
            }
            
        except Exception as e:
            logger.error(f"Error parsing text string: {e}")
            return {
                'success': False,
                'error': str(e),
                'text': '',
                'metadata': {}
            }
    
    def validate_file(self, file_path: str) -> bool:
        """Validate if file is a valid text file"""
        try:
            path = Path(file_path)
            if not path.suffix.lower() in self.supported_extensions:
                return False
            
            # Try to read first 100 bytes
            with open(file_path, 'r', encoding='utf-8') as file:
                file.read(100)
            return True
        except Exception:
            return False
