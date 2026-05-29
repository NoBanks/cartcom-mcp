"""Cart.com API client for the MCP server."""

import os
import json
import asyncio
from typing import Any, Optional

import httpx


class CartcomAPIError(Exception):
    """Custom exception for Cart.com API errors."""
    
    def __init__(
        self,
        message: str,
        status_code: Optional[int] = None,
        response_body: Optional[dict] = None
    ):
        super().__init__(message)
        self.status_code = status_code
        self.response_body = response_body


class CartcomClient:
    """Async client for Cart.com Commerce Engine REST API."""
    
    def __init__(self):
        self.access_token = os.environ.get("CARTCOM_ACCESS_TOKEN")
        self.base_url = os.environ.get("CARTCOM_STORE_BASE_URL")
        
        if not self.access_token:
            raise ValueError("CARTCOM_ACCESS_TOKEN environment variable is required")
        if not self.base_url:
            raise ValueError("CARTCOM_STORE_BASE_URL environment variable is required")
        
        self.base_url = self.base_url.rstrip("/")
    
    def _get_headers(self) -> dict[str, str]:
        """Return headers for all API requests."""
        return {
            "X-AC-Auth-Token": self.access_token,
            "Content-Type": "application/json",
        }
    
    async def get(
        self,
        path: str,
        params: Optional[dict[str, Any]] = None
    ) -> dict[str, Any]:
        """Perform a GET request to the Cart.com API."""
        url = self.base_url + "/api/v1/" + path.lstrip("/")
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                url,
                headers=self._get_headers(),
                params=params
            )
            
            if response.status_code == 429:
                retry_after = int(response.headers.get("Retry-After", "60"))
                return {
                    "error": "rate_limited",
                    "retry_after_seconds": retry_after
                }
            
            if response.status_code == 404:
                return {"error": "not_found"}
            
            if response.status_code >= 400:
                try:
                    body = response.json()
                except Exception:
                    body = {"raw": response.text}
                raise CartcomAPIError(
                    "API request failed: " + str(response.status_code),
                    status_code=response.status_code,
                    response_body=body
                )
            
            call_limit = response.headers.get("X-AC-Call-Limit")
            result = response.json()
            
            if call_limit:
                result["_call_limit"] = call_limit
            
            return result
    
    async def post(
        self,
        path: str,
        body: dict[str, Any]
    ) -> dict[str, Any]:
        """Perform a POST request to the Cart.com API."""
        url = self.base_url + "/api/v1/" + path.lstrip("/")
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                url,
                headers=self._get_headers(),
                json=body
            )
            
            if response.status_code == 429:
                retry_after = int(response.headers.get("Retry-After", "60"))
                return {
                    "error": "rate_limited",
                    "retry_after_seconds": retry_after
                }
            
            if response.status_code == 404:
                return {"error": "not_found"}
            
            if response.status_code >= 400:
                try:
                    resp_body = response.json()
                except Exception:
                    resp_body = {"raw": response.text}
                raise CartcomAPIError(
                    "API request failed: " + str(response.status_code),
                    status_code=response.status_code,
                    response_body=resp_body
                )
            
            call_limit = response.headers.get("X-AC-Call-Limit")
            result = response.json()
            
            if call_limit:
                result["_call_limit"] = call_limit
            
            return result
    
    async def delete(
        self,
        path: str
    ) -> dict[str, Any]:
        """Perform a DELETE request to the Cart.com API."""
        url = self.base_url + "/api/v1/" + path.lstrip("/")
        
        async with httpx.AsyncClient() as client:
            response = await client.delete(
                url,
                headers=self._get_headers()
            )
            
            if response.status_code == 429:
                retry_after = int(response.headers.get("Retry-After", "60"))
                return {
                    "error": "rate_limited",
                    "retry_after_seconds": retry_after
                }
            
            if response.status_code == 404:
                return {"error": "not_found"}
            
            if response.status_code >= 400:
                try:
                    resp_body = response.json()
                except Exception:
                    resp_body = {"raw": response.text}
                raise CartcomAPIError(
                    "API request failed: " + str(response.status_code),
                    status_code=response.status_code,
                    response_body=resp_body
                )
            
            if response.text:
                return response.json()
            
            return {"success": True}
    
    async def rate_limit_sleep(self, response: httpx.Response) -> None:
        """Sleep for the duration specified in Retry-After header."""
        retry_after = response.headers.get("Retry-After", "60")
        await asyncio.sleep(int(retry_after))
