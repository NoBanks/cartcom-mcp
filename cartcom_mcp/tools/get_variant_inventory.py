"""Tool: get_variant_inventory - Retrieve current warehouse quantity in stock for a product ID."""

from typing import Any
from mcp.server.fastmcp import Context

from cartcom_mcp.schemas import GetVariantInventoryInput
from cartcom_mcp.client import CartcomClient, CartcomAPIError


def register_get_variant_inventory(mcp) -> None:
    """Register the get_variant_inventory tool with the MCP server."""

    @mcp.tool(
        name="get_variant_inventory",
        description="Retrieve current warehouse quantity in stock for a product ID. Used by AI shopping + inventory agents.",
        input_schema=GetVariantInventoryInput.model_json_schema(),
    )
    async def get_variant_inventory(
        product_id: int,
        context: Context,
    ) -> str:
        """
        Get the current inventory quantity for a product.

        Args:
            product_id: The unique product catalog ID.
            context: MCP server context.

        Returns:
            JSON string with product_id and quantity_in_stock, or error.
        """
        client = CartcomClient()

        try:
            params = {"product_id": str(product_id)}
            response = await client.get("/api/v1/inventory.json", params=params)

            result = {
                "product_id": product_id,
                "quantity_in_stock": response.get("quantity_in_stock", 0),
            }

            return "Result: " + str(result)

        except CartcomAPIError as e:
            if e.status_code == 404:
                error_result = {"error": "not_found"}
                return "Error: " + str(error_result)
            error_result = {"error": "api_error", "message": str(e)}
            return "Error: " + str(error_result)

        except Exception as e:
            error_result = {"error": "unexpected_error", "message": str(e)}
            return "Error: " + str(error_result)
