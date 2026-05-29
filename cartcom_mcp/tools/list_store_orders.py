"""Tool: list_store_orders - Retrieve recent e-commerce store orders."""

from typing import Any

from mcp.server.fastmcp import Context

from cartcom_mcp.schemas import ListStoreOrdersInput
from cartcom_mcp.client import CartcomClient, CartcomAPIError


async def list_store_orders(
    ctx: Context,
    input_data: ListStoreOrdersInput,
) -> dict[str, Any]:
    """
    Retrieve recent e-commerce store orders with transactional totals.
    Used by AI merchant-ops + reporting agents.

    Args:
        ctx: MCP server context
        input_data: Input schema with page and count parameters

    Returns:
        Dictionary with total_count and orders list
    """
    client = CartcomClient()

    page = input_data.page
    count = input_data.count

    params = {
        "page": page,
        "count": count,
    }

    try:
        response = await client.get("/api/v1/orders.json", params=params)

        orders = response.get("orders", [])
        simplified_orders = []
        for order in orders:
            simplified_orders.append({
                "id": order.get("id"),
                "order_status_id": order.get("order_status_id"),
                "total": order.get("total"),
            })

        return {
            "total_count": response.get("total_count", len(orders)),
            "orders": simplified_orders,
        }

    except CartcomAPIError as e:
        if e.rate_limited:
            return {
                "error": "rate_limited",
                "retry_after_seconds": e.retry_after_seconds,
            }
        return {"error": str(e)}

    except Exception as e:
        return {"error": f"unexpected_error: {str(e)}"}
