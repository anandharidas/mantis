"""Generic API data source plugin."""

from typing import List, Optional, Dict, Any, Callable
import logging

from .base import BaseDataSource, Document

logger = logging.getLogger(__name__)


class APIDataSource(BaseDataSource):
    """Generic data source for REST APIs."""
    
    def __init__(
        self,
        url: str,
        method: str = "GET",
        headers: Optional[Dict[str, str]] = None,
        params: Optional[Dict[str, Any]] = None,
        auth: Optional[Dict[str, str]] = None,
        data_extractor: Optional[str] = None,
        **kwargs
    ):
        """
        Initialize API data source.
        
        Args:
            url: API endpoint URL
            method: HTTP method (GET, POST, etc.)
            headers: HTTP headers
            params: Query parameters or request body
            auth: Authentication config (e.g., {"type": "bearer", "token": "..."})
            data_extractor: JSONPath expression to extract data array (e.g., "$.items")
        """
        super().__init__(**kwargs)
        self.url = url
        self.method = method.upper()
        self.headers = headers or {}
        self.params = params or {}
        self.auth = auth or {}
        self.data_extractor = data_extractor
        
        if not self.validate_config():
            raise ValueError("Invalid API configuration")
    
    def validate_config(self) -> bool:
        """Validate API configuration."""
        if not self.url or not isinstance(self.url, str):
            return False
        if self.method not in ["GET", "POST", "PUT", "PATCH"]:
            return False
        return True
    
    def _get_auth_headers(self) -> Dict[str, str]:
        """Get authentication headers."""
        auth_headers = {}
        if self.auth:
            auth_type = self.auth.get("type", "").lower()
            if auth_type == "bearer":
                token = self.auth.get("token")
                if token:
                    auth_headers["Authorization"] = f"Bearer {token}"
            elif auth_type == "basic":
                # Basic auth would be handled by requests.auth
                pass
        return auth_headers
    
    def _extract_data(self, response_data: Any) -> List[Any]:
        """Extract data array from response using JSONPath if specified."""
        if not self.data_extractor:
            # If response is already a list, return it
            if isinstance(response_data, list):
                return response_data
            # Otherwise, wrap in list
            return [response_data]
        
        try:
            from jsonpath_ng import parse
            jsonpath_expr = parse(self.data_extractor)
            matches = [match.value for match in jsonpath_expr.find(response_data)]
            return matches if matches else []
        except ImportError:
            logger.warning("jsonpath-ng not installed, using direct response")
            return [response_data] if not isinstance(response_data, list) else response_data
        except Exception as e:
            logger.warning(f"Error extracting data with JSONPath: {e}")
            return [response_data] if not isinstance(response_data, list) else response_data
    
    def _convert_to_document(self, item: Any, index: int = 0) -> Document:
        """Convert API response item to Document."""
        if isinstance(item, dict):
            title = item.get("title") or item.get("name") or item.get("id") or f"Item {index}"
            content = item.get("content") or item.get("body") or item.get("description") or str(item)
            metadata = {k: v for k, v in item.items() if k not in ["title", "name", "content", "body", "description"]}
        elif isinstance(item, str):
            title = f"Document {index}"
            content = item
            metadata = {}
        else:
            title = f"Document {index}"
            content = str(item)
            metadata = {}
        
        return Document(
            title=str(title),
            content=str(content),
            source=self.url,
            metadata=metadata
        )
    
    def fetch(self) -> List[Document]:
        """Fetch documents from API."""
        try:
            import requests
            
            headers = {**self.headers, **self._get_auth_headers()}
            
            # Prepare request
            if self.method == "GET":
                response = requests.get(
                    self.url,
                    headers=headers,
                    params=self.params
                )
            elif self.method == "POST":
                response = requests.post(
                    self.url,
                    headers=headers,
                    json=self.params
                )
            else:
                response = requests.request(
                    self.method,
                    self.url,
                    headers=headers,
                    json=self.params
                )
            
            response.raise_for_status()
            response_data = response.json()
            
            # Extract data array
            items = self._extract_data(response_data)
            
            # Convert to documents
            documents = [
                self._convert_to_document(item, i)
                for i, item in enumerate(items)
            ]
            
            logger.info(f"Fetched {len(documents)} documents from API: {self.url}")
            return documents
            
        except ImportError:
            logger.error("requests library not installed. Install it with: pip install requests")
            return []
        except Exception as e:
            logger.error(f"Error fetching API data: {e}")
            return []

