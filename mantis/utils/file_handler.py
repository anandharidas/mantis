"""File handling utilities for document storage."""

from pathlib import Path
from typing import Optional
import logging

from ..data_sources.base import Document

logger = logging.getLogger(__name__)


class FileHandler:
    """Handles file operations for documents."""
    
    def __init__(self, output_dir: str = "data", max_file_size_mb: int = 10):
        """
        Initialize file handler.
        
        Args:
            output_dir: Directory to save files
            max_file_size_mb: Maximum file size in MB
        """
        self.output_dir = Path(output_dir)
        self.max_file_size_mb = max_file_size_mb
        self.max_file_size_bytes = max_file_size_mb * 1024 * 1024
        
        # Create output directory
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def save_document(self, document: Document, source_name: str = "unknown") -> Optional[Path]:
        """
        Save a document to a file.
        
        Args:
            document: Document to save
            source_name: Name of the data source
        
        Returns:
            Path to saved file, or None if saving failed
        """
        try:
            # Create source directory
            source_dir = self.output_dir / source_name
            source_dir.mkdir(parents=True, exist_ok=True)
            
            # Prepare content
            content = f"{document.title}\n\n{document.content}"
            content_bytes = content.encode('utf-8')
            
            # Check if content exceeds max size
            if len(content_bytes) > self.max_file_size_mb:
                logger.warning(
                    f"Document '{document.title}' exceeds max size. "
                    f"Size: {len(content_bytes) / 1024 / 1024:.2f} MB, "
                    f"Max: {self.max_file_size_mb} MB. Truncating."
                )
                # Truncate content
                max_bytes = int(self.max_file_size_bytes * 0.95)  # Leave some margin
                content = content.encode('utf-8')[:max_bytes].decode('utf-8', errors='ignore')
            
            # Generate filename
            safe_title = "".join(c for c in document.title if c.isalnum() or c in (' ', '-', '_')).rstrip()
            safe_title = safe_title[:50]  # Limit filename length
            filename = f"{safe_title}.txt" if safe_title else "document.txt"
            
            # Ensure unique filename
            file_path = source_dir / filename
            counter = 1
            while file_path.exists():
                name_part = file_path.stem
                file_path = source_dir / f"{name_part}_{counter}.txt"
                counter += 1
            
            # Save file
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            logger.debug(f"Saved document to {file_path}")
            return file_path
            
        except Exception as e:
            logger.error(f"Error saving document: {e}")
            return None

