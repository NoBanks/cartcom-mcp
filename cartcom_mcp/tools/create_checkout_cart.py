"""Tool: create_checkout_cart - Initialize a shopping cart checkout session."""

import os
import json
from typing import Any

from mcp.server.fastmcp import Context

from cartcom_mcp.schemas import CreateCheckoutCartInput


def register_create_checkout_cart(mcp):
    """Register the create_checkout_cart tool with the MCP server."""

    @mcp.tool(
        name="create_checkout_cart",
        description="Initialize an active shopping cart checkout session for an assigned customer. "
                    "Gated by CARTCOM_ALLOW_WRITE_ACTIONS=true since this creates a real cart object."
    )
    async def create_checkout_cart(
        ctx: Context,
        customer_email: str,
        product_id: int,
        quantity: int = 1
    ) -> str:
        """Create a checkout cart with the specified product and customer."""
        
        # Check write actions flag
        allow_write = os.environ.get("CARTCOM_ALLOW_WRITE_ACTIONS", "false")
        if allow_write.lower() != "true":
            return json.dumps({
                "error": "write_actions_disabled"
            })
        
        # Get client from context
        client = ctx.request_context.client
        
        # Prepare request body
        body = {
            "customer": {"email": customer_email},
            "items": [{"product_id": product_id, "quantity": quantity}]
        }
        
        try:
            response = await client.post("/api/v1/carts.json", json=body)
            
            if response.status_code == 429:
                retry_after = int(response.headers.get("Retry-After", 10))
                return json.dumps({
                    "error": "rate_limited",
                    "retry_after_seconds": retry_after
                })
            
            if response.status_code == 201:
                data = response.json()
                return json.dumps({
                    "id": data.get("id"),
                    "total": data.get("total")
                })
            
            return json.dumps({
                "error": "unexpected_response",
                "status_code": response.status_code
            })
            
        except Exception as e:
            return json.dumps({
                "error": str(e)
            })
    
    return create_checkout_cart
