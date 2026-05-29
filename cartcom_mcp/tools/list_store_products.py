"""Tool: list_store_products - Query the e-commerce product catalog with optional pagination."""

from typing import Any
from mcp.types import Tool, ToolInputSchema, ToolProperty

from cartcom_mcp.schemas import ListStoreProductsInput
from cartcom_mcp.client import CartcomClient


def get_tool() -> Tool:
    """Return the tool definition for list_store_products."""
    return Tool(
        name="list_store_products",
        description="Query the e-commerce product catalog with optional pagination. Used by AI shopping agents to surface available products.",
        inputSchema=ToolInputSchema(
            properties={
                "page": ToolProperty(
                    type="integer",
                    description="Page number for pagination",
                    default=1,
                    minimum=1,
                ),
                "count": ToolProperty(
                    type="integer",
                    description="Number of products to return per page",
                    default=100,
                    minimum=1,
                    maximum=250,
                ),
            },
            required=[],
        ),
    )


async def execute(client: CartcomClient, input_data: ListStoreProductsInput) -> dict[str, Any]:
    """Execute the list_store_products tool.
    
    Args:
        client: The Cart.com API client instance.
        input_data: Validated input schema with page and count.
    
    Returns:
        Dictionary containing total_count, next_page, and products list.
    """
    params = {
        "page": input_data.page,
        "count": input_data.count,
    }
    
    response = await client.get("/api/v1/products.json", params=params)
    
    products = []
    for item in response.get("products", []):
        products.append({
            "id": item.get("id"),
            "item_name": item.get("item_name"),
            "item_number": item.get("item_number"),
            "price": item.get("price"),
        })
    
    return {
        "total_count": response.get("total_count", 0),
        "next_page": response.get("next_page", ""),
        "products": products,
    }
