"""Tool for creating a new product in the Cart.com store catalog."""

import os
import json
from typing import Any

from mcp.types import Tool, TextContent

from cartcom_mcp.schemas import CreateStoreProductInput


def get_tool_definition() -> Tool:
    """Return the MCP tool definition for create_store_product."""
    return Tool(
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
    )


async def handle_create_store_product(arguments: dict[str, Any], client: Any) -> list[TextContent]:
    """Handle the create_store_product tool call.
    
    Args:
        arguments: The input arguments from the MCP request.
        client: The CartcomClient instance for making API calls.
    
    Returns:
        A list containing a TextContent object with the result.
    """
    allow_write = os.environ.get("CARTCOM_ALLOW_WRITE_ACTIONS", "false")
    
    if allow_write != "true":
        result = {"error": "write_actions_disabled"}
        return [TextContent(type="text", text=json.dumps(result))]
    
    try:
        validated_input = CreateStoreProductInput(**arguments)
    except Exception as e:
        result = {"error": "validation_error", "message": str(e)}
        return [TextContent(type="text", text=json.dumps(result))]
    
    body = {
        "item_name": validated_input.item_name,
        "item_number": validated_input.item_number,
        "price": validated_input.price
    }
    
    try:
        response_data = await client.post("/api/v1/products.json", body)
        result = {
            "id": response_data.get("id"),
            "item_name": response_data.get("item_name"),
            "item_number": response_data.get("item_number"),
            "price": response_data.get("price")
        }
        return [TextContent(type="text", text=json.dumps(result))]
    except Exception as e:
        result = {"error": "api_error", "message": str(e)}
        return [TextContent(type="text", text=json.dumps(result))]
