# cartcom-mcp

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![MCP](https://img.shields.io/badge/MCP-compatible-green.svg)](https://modelcontextprotocol.io)

MCP server for [Cart.com](https://cart.com) Commerce Engine, the headless commerce platform that publicly committed to expanding agentic AI capabilities (autonomous inventory routing, automated workflow tools, shipping reductions) after their March 2026 Series D fundraise. 5 tools for AI shopping agents, inventory bots, and merchant-ops automation to query catalog, list orders, check stock, add products (env-gated), and initialize checkout carts (env-gated).

As of May 2026 Cart.com does not ship an official MCP server and there are no public community-built MCP servers in the wild. This is the first install-ready Python MCP for the Cart.com Commerce Engine REST API.

## The 5 tools

| Tool | Purpose | Operation |
|---|---|---|
| `list_store_products` | Query the e-commerce product catalog with optional pagination | Read |
| `create_store_product` | Add a new product listing to the online store catalog | Write (env-gated) |
| `list_store_orders` | Retrieve recent e-commerce store orders with transactional totals | Read |
| `get_variant_inventory` | Retrieve current warehouse quantity in stock for a product ID | Read |
| `create_checkout_cart` | Initialize an active shopping cart checkout session for an assigned customer | Write (env-gated) |

The two write tools are gated by `CARTCOM_ALLOW_WRITE_ACTIONS=true`. Default install is read-only, no real catalog or cart writes happen unless the operator explicitly opts in.

## Install

```bash
pip install cartcom-mcp
```

## Configure

```bash
export CARTCOM_ACCESS_TOKEN="your-cartcom-api-access-token"
export CARTCOM_STORE_BASE_URL="https://your-store.com"   # or your Cart.com-assigned domain
export CARTCOM_ALLOW_WRITE_ACTIONS="false"   # set to "true" to enable create_store_product + create_checkout_cart
```

Cart.com Commerce Engine API tokens are issued per-store in the merchant admin. This MCP does NOT mint tokens, the merchant generates one and passes it via env var.

## Use with Claude Desktop

```json
{
  "mcpServers": {
    "cartcom": {
      "command": "cartcom-mcp",
      "env": {
        "CARTCOM_ACCESS_TOKEN": "your-cartcom-api-access-token",
        "CARTCOM_STORE_BASE_URL": "https://your-store.com",
        "CARTCOM_ALLOW_WRITE_ACTIONS": "false"
      }
    }
  }
}
```

Restart Claude Desktop. The 5 Cart.com tools are now available to the agent.

## Use case: AI shopping agent + inventory bot + merchant-ops automation

Read-only flow (safe, default):

1. Call `list_store_products(page, count)` to surface the catalog
2. Call `get_variant_inventory(product_id)` to check stock for a specific product
3. Call `list_store_orders(page, count)` for merchant-ops reporting

Booking-enabled flow (after `CARTCOM_ALLOW_WRITE_ACTIONS=true`):

4. Call `create_store_product(item_name, item_number, price)` to add a new SKU
5. Call `create_checkout_cart(customer_email, product_id, quantity)` to initialize a checkout session

## Architecture

- Public MIT-licensed wrapper around the Cart.com Commerce Engine REST API
- Base URL is the merchant store URL plus `/api/v1/`
- Async HTTP via `httpx`
- pydantic v2 input validation
- Custom-header auth: `X-AC-Auth-Token: <access_token>`
- Plan-based rate limiting (Steel 5/10s, Bronze 10/10s, Silver 20/10s, Gold-plus 50/10s)
- Rate-limit aware: catches 429 with `Retry-After` header, returns clean error
- Reads `X-AC-Call-Limit` response header to surface plan budget when useful

## Development

```bash
git clone https://github.com/NoBanks/cartcom-mcp.git
cd cartcom-mcp
pip install -e ".[dev]"
pytest
```

## License

MIT. See [LICENSE](LICENSE).

## Author

Ryan Hammer (NoBanks). Solo founder + engineer. Built this and 18 other MCP servers as part of a sprint to expose AI agent rails for the products and platforms shipping in 2026. Cart.com MCP specifically tracks Omair Tariq's public push toward agentic AI capabilities at Cart.com after their Series D.

- GitHub: [@NoBanks](https://github.com/NoBanks)
- X/Twitter: [@livingagentic](https://x.com/livingagentic)
- Sites: [livingagentic.me](https://livingagentic.me), [nohumannearby.com](https://nohumannearby.com)

Open to AI engineering roles, contract or full-time, remote-only.
