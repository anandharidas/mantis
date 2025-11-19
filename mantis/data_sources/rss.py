"""RSS feed data source plugin."""

import feedparser
from typing import List
import logging

from .base import BaseDataSource, Document

logger = logging.getLogger(__name__)


class RSSDataSource(BaseDataSource):
    """Data source for RSS feeds."""
    
    def __init__(self, url: str, **kwargs):
        """
        Initialize RSS data source.
        
        Args:
            url: URL of the RSS feed
        """
        super().__init__(**kwargs)
        self.url = url
        if not self.validate_config():
            raise ValueError("Invalid RSS configuration")
    
    def validate_config(self) -> bool:
        """Validate RSS feed URL."""
        if not self.url or not isinstance(self.url, str):
            return False
        return True
    
    def fetch(self) -> List[Document]:
        """Fetch documents from RSS feed."""
        try:
            feed = feedparser.parse(self.url)
            documents = []
            
            for entry in feed.entries:
                # Combine title and description/summary
                content = entry.get('title', '')
                if 'summary' in entry:
                    content += '\n\n' + entry.summary
                elif 'description' in entry:
                    content += '\n\n' + entry.description
                
                doc = Document(
                    title=entry.get('title', 'Untitled'),
                    content=content,
                    source=self.url,
                    metadata={
                        'link': entry.get('link', ''),
                        'published': entry.get('published', ''),
                        'author': entry.get('author', ''),
                    }
                )
                documents.append(doc)
            
            logger.info(f"Fetched {len(documents)} documents from RSS feed: {self.url}")
            return documents
            
        except Exception as e:
            logger.error(f"Error fetching RSS feed {self.url}: {e}")
            return []

