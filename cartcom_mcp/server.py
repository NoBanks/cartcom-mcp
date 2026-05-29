"""Cart.com MCP Server - Main entry point."""

import os
import sys
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from cartcom_mcp.schemas import (
    ListStoreProductsInput,
    CreateStoreProductInput,
    ListStoreOrdersInput,
    GetVariantInventoryInput,
    CreateCheckoutCartInput,
)
from cartcom_mcp.client import CartcomClient, CartcomAPIError


APP_NAME = "cartcom-mcp"
VERSION = "1.0.0"

server = Server(APP_NAME)


def _get_client() -> CartcomClient:
    """Get configured Cart.com API client from environment."""
    access_token = os.environ.get("CARTCOM_ACCESS_TOKEN")
    store_base_url = os.environ.get("CARTCOM_STORE_BASE_URL")
    
    if not access_token:
        raise ValueError("CARTCOM_ACCESS_TOKEN environment variable is required")
    if not store_base_url:
        raise ValueError("CARTCOM_STORE_BASE_URL environment variable is required")
    
    return CartcomClient(
        access_token=access_token,
        store_base_url=store_base_url,
    )


def _write_actions_enabled() -> bool:
    """Check if write actions are enabled via environment variable."""
    return os.environ.get("CARTCOM_ALLOW_WRITE_ACTIONS", "").lower() == "true"


def _format_error(error: str, details: Any = None) -> str:
    """Format error response as JSON string."""
    if details:
        import json
        return json.dumps({"error": error, "details": details})
    import json
    return json.dumps({"error": error})


@server.list_tools()
async def list_tools() -> list[Tool]:
    """List all available MCP tools."""
    return [
        Tool(
            name="list_store_products",
            description="Query the e-commerce product catalog with optional pagination. Used by AI shopping agents to surface available products.",
            inputSchema={
                "type": "object",
                "properties": {
                    "page": {
                        "type": "integer",
                        "default": 1,
                        "minimum": 1,
                        "description": "Page number for pagination (default: 1)"
                    },
                    "count": {
                        "type": "integer",
                        "default": 100,
                        "minimum": 1,
                        "maximum": 250,
                        "description": "Number of products per page (default: 100, max: 250)"
                    }
                },
                "required": []
            }
        ),
        Tool(
            name="create_store_product",
            description="Add a new product listing to the online store catalog. Gated by CARTCOM_ALLOW_WRITE_ACTIONS=true since this modifies the merchant catalog.",
            inputSchema={
                "type": "object",
                "properties": {
                    "item_name": {
                        "type": "string",
                        "description": "Display name of the product"
                    },
                    "item_number": {
                        "type": "string",
                        "description": "Unique SKU or model number"
                    },
                    "price": {
                        "type": "number",
                        "description": "Product retail price"
                    }
                },
                "required": ["item_name", "item_number", "price"]
            }
        ),
        Tool(
            name="list_store_orders",
            description="Retrieve recent e-commerce store orders with transactional totals. Used by AI merchant-ops and reporting agents.",
            inputSchema={
                "type": "object",
                "properties": {
                    "page": {
                        "type": "integer",
                        "default": 1,
                        "minimum": 1,
                        "description": "Page number for pagination (default: 1)"
                    },
                    "count": {
                        "type": "integer",
                        "default": 100,
                        "minimum": 1,
                        "maximum": 250,
                        "description": "Number of orders per page (default: 100, max: 250)"
                    }
                },
                "required": []
            }
        ),
        Tool(
            name="get_variant_inventory",
            description="Retrieve current warehouse quantity in stock for a product ID. Used by AI shopping and inventory agents.",
            inputSchema={
                "type": "object",
                "properties": {
                    "product_id": {
                        "type": "integer",
                        "description": "The unique product catalog ID"
                    }
                },
                "required": ["product_id"]
            }
        ),
        Tool(
            name="create_checkout_cart",
            description="Initialize an active shopping cart checkout session for an assigned customer. Gated by CARTCOM_ALLOW_WRITE_ACTIONS=true since this creates a real cart object.",
            inputSchema={
                "type": "object",
                "properties": {
                    "customer_email": {
                        "type": "string",
                        "format": "email",
                        "description": "Email address of the customer"
                    },
                    "product_id": {
                        "type": "integer",
                        "description": "Product ID to add to cart"
                    },
                    "quantity": {
                        "type": "integer",
                        "minimum": 1,
                        "default": 1,
                        "description": "Quantity to add (default: 1)"
                    }
                },
                "required": ["customer_email", "product_id", "quantity"]
            }
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls for Cart.com Commerce Engine operations."""
    import json
    
    client = _get_client()
    
    try:
        if name == "list_store_products":
            input_data = ListStoreProductsInput(**arguments)
            result = await client.get(
                "/api/v1/products.json",
                params={"page": input_data.page, "count": input_data.count}
            )
            return [TextContent(type="text", text=json.dumps(result))]
        
        elif name == "create_store_product":
            if not _write_actions_enabled():
                return [TextContent(
                    type="text",
                    text=json.dumps({"error": "write_actions_disabled"})
                )]
            input_data = CreateStoreProductInput(**arguments)
            result = await client.post(
                "/api/v1/products.json",
                body={
                    "item_name": input_data.item_name,
                    "item_number": input_data.item_number,
                    "price": input_data.price
                }
            )
            return [TextContent(type="text", text=json.dumps(result))]
        
        elif name == "list_store_orders":
            input_data = ListStoreOrdersInput(**arguments)
            result = await client.get(
                "/api/v1/orders.json",
                params={"page": input_data.page, "count": input_data.count}
            )
            return [TextContent(type="text", text=json.dumps(result))]
        
        elif name == "get_variant_inventory":
            input_data = GetVariantInventoryInput(**arguments)
            result = await client.get(
                "/api/v1/inventory.json",
                params={"product_id": input_data.product_id}
            )
            return [TextContent(type="text", text=json.dumps(result))]
        
        elif name == "create_checkout_cart":
            if not _write_actions_enabled():
                return [TextContent(
                    type="text",
                    text=json.dumps({"error": "write_actions_disabled"})
                )]
            input_data = CreateCheckoutCartInput(**arguments)
            result = await client.post(
                "/api/v1/carts.json",
                body={
                    "customer": {"email": input_data.customer_email},
                    "items": [{"product_id": input_data.product_id, "quantity": input_data.quantity}]
                }
            )
            return [TextContent(type="text", text=json.dumps(result))]
        
        else:
            return [TextContent(
                type="text",
                text=json.dumps({"error": "unknown_tool", "tool": name})
            )]
    
    except CartcomAPIError as e:
        return [TextContent(type="text", text=json.dumps({"error": e.message, "status_code": e.status_code}))]
    except Exception as e:
        return [TextContent(type="text", text=json.dumps({"error": "internal_error", "message": str(e)}))]


async def main() -> None:
    """Main entry point for the MCP server."""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )


def main_sync() -> None:
    """Synchronous wrapper for console script entry point."""
    import asyncio
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        sys.exit(0)
    except Exception as e:
        print(f"Error starting server: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main_sync()
