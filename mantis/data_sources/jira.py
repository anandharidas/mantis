"""JIRA/JSM data source plugin using JQL queries."""

from typing import List, Optional
import logging

from .base import BaseDataSource, Document

logger = logging.getLogger(__name__)


class JiraDataSource(BaseDataSource):
    """Data source for JIRA/JSM using JQL queries."""
    
    def __init__(
        self,
        server_url: str,
        jql_query: str,
        username: Optional[str] = None,
        api_token: Optional[str] = None,
        **kwargs
    ):
        """
        Initialize JIRA data source.
        
        Args:
            server_url: JIRA server URL (e.g., https://your-domain.atlassian.net)
            jql_query: JQL query string
            username: JIRA username (optional if using API token)
            api_token: JIRA API token (optional if using OAuth)
        """
        super().__init__(**kwargs)
        self.server_url = server_url.rstrip('/')
        self.jql_query = jql_query
        self.username = username
        self.api_token = api_token
        
        if not self.validate_config():
            raise ValueError("Invalid JIRA configuration")
    
    def validate_config(self) -> bool:
        """Validate JIRA configuration."""
        if not self.server_url or not self.jql_query:
            return False
        return True
    
    def _get_auth(self):
        """Get authentication tuple for requests."""
        if self.username and self.api_token:
            return (self.username, self.api_token)
        return None
    
    def fetch(self) -> List[Document]:
        """Fetch documents from JIRA using JQL query."""
        try:
            import requests
            
            auth = self._get_auth()
            headers = {
                'Accept': 'application/json',
                'Content-Type': 'application/json'
            }
            
            # JIRA REST API endpoint for search
            search_url = f"{self.server_url}/rest/api/3/search"
            
            params = {
                'jql': self.jql_query,
                'maxResults': 100,
                'fields': 'summary,description,comments,created,updated,reporter'
            }
            
            documents = []
            start_at = 0
            
            while True:
                params['startAt'] = start_at
                response = requests.get(
                    search_url,
                    params=params,
                    auth=auth,
                    headers=headers
                )
                response.raise_for_status()
                
                data = response.json()
                issues = data.get('issues', [])
                
                if not issues:
                    break
                
                for issue in issues:
                    fields = issue.get('fields', {})
                    
                    # Combine summary, description, and comments
                    content_parts = []
                    
                    if fields.get('summary'):
                        content_parts.append(f"Title: {fields['summary']}")
                    
                    if fields.get('description'):
                        desc = fields['description']
                        # Handle JIRA's description format (could be dict or string)
                        if isinstance(desc, dict):
                            # Extract text from JIRA's structured content
                            text_content = self._extract_text_from_jira_content(desc)
                            content_parts.append(f"Description: {text_content}")
                        else:
                            content_parts.append(f"Description: {desc}")
                    
                    # Add comments
                    comments = fields.get('comment', {}).get('comments', [])
                    if comments:
                        comment_texts = []
                        for comment in comments:
                            comment_body = comment.get('body', '')
                            if isinstance(comment_body, dict):
                                comment_text = self._extract_text_from_jira_content(comment_body)
                            else:
                                comment_text = comment_body
                            comment_texts.append(comment_text)
                        if comment_texts:
                            content_parts.append(f"Comments:\n" + "\n\n".join(comment_texts))
                    
                    content = "\n\n".join(content_parts) if content_parts else "No content"
                    
                    doc = Document(
                        title=fields.get('summary', f"Issue {issue.get('key', 'Unknown')}"),
                        content=content,
                        source=f"{self.server_url}/browse/{issue.get('key', '')}",
                        metadata={
                            'key': issue.get('key', ''),
                            'created': fields.get('created', ''),
                            'updated': fields.get('updated', ''),
                            'reporter': fields.get('reporter', {}).get('displayName', ''),
                            'status': fields.get('status', {}).get('name', ''),
                        }
                    )
                    documents.append(doc)
                
                start_at += len(issues)
                
                # Check if there are more results
                if start_at >= data.get('total', 0):
                    break
            
            logger.info(f"Fetched {len(documents)} documents from JIRA")
            return documents
            
        except ImportError:
            logger.error("requests library not installed. Install it with: pip install requests")
            return []
        except Exception as e:
            logger.error(f"Error fetching JIRA data: {e}")
            return []
    
    def _extract_text_from_jira_content(self, content: dict) -> str:
        """Extract plain text from JIRA's structured content format."""
        if not isinstance(content, dict):
            return str(content)
        
        # Handle JIRA's ADF (Atlassian Document Format) or other formats
        text_parts = []
        
        if 'content' in content:
            for item in content.get('content', []):
                if item.get('type') == 'paragraph':
                    for para_content in item.get('content', []):
                        if para_content.get('type') == 'text':
                            text_parts.append(para_content.get('text', ''))
                elif item.get('type') == 'text':
                    text_parts.append(item.get('text', ''))
        
        return ' '.join(text_parts) if text_parts else str(content)

