"""Pydantic v2 schemas for Cart.com MCP server."""

from pydantic import BaseModel, Field, field_validator


class ListStoreProductsInput(BaseModel):
    """Input schema for list_store_products tool."""

    page: int = Field(default=1, ge=1, description="Page number for pagination")
    count: int = Field(default=100, ge=1, le=250, description="Number of items per page")


class CreateStoreProductInput(BaseModel):
    """Input schema for create_store_product tool."""

    item_name: str = Field(description="Display name of the product")
    item_number: str = Field(description="Unique SKU or model number")
    price: float = Field(description="Product retail price")

    @field_validator("price")
    @classmethod
    def price_must_be_non_negative(cls, v: float) -> float:
        if v < 0:
            raise ValueError("price must be non-negative")
        return v


class ListStoreOrdersInput(BaseModel):
    """Input schema for list_store_orders tool."""

    page: int = Field(default=1, ge=1, description="Page number for pagination")
    count: int = Field(default=100, ge=1, le=250, description="Number of items per page")


class GetVariantInventoryInput(BaseModel):
    """Input schema for get_variant_inventory tool."""

    product_id: int = Field(description="The unique product catalog ID")


class CreateCheckoutCartInput(BaseModel):
    """Input schema for create_checkout_cart tool."""

    customer_email: str = Field(description="Customer email address")
    product_id: int = Field(description="Product ID to add to cart")
    quantity: int = Field(default=1, ge=1, description="Quantity to add to cart")

    @field_validator("customer_email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        if "@" not in v or "." not in v.split("@")[-1]:
            raise ValueError("customer_email must be a valid email address")
        return v


class ProductSchema(BaseModel):
    """Schema for product data returned from API."""

    id: int
    item_name: str
    item_number: str
    price: float


class OrderSchema(BaseModel):
    """Schema for order data returned from API."""

    id: int
    order_status_id: int
    total: float


class InventorySchema(BaseModel):
    """Schema for inventory data returned from API."""

    product_id: int
    quantity_in_stock: int


class CartSchema(BaseModel):
    """Schema for cart data returned from API."""

    id: str
    total: float


class ListStoreProductsOutput(BaseModel):
    """Output schema for list_store_products tool."""

    total_count: int
    next_page: str | None
    products: list[ProductSchema]


class CreateStoreProductOutput(BaseModel):
    """Output schema for create_store_product tool."""

    id: int
    item_name: str
    item_number: str
    price: float


class ListStoreOrdersOutput(BaseModel):
    """Output schema for list_store_orders tool."""

    total_count: int
    orders: list[OrderSchema]


class GetVariantInventoryOutput(BaseModel):
    """Output schema for get_variant_inventory tool."""

    product_id: int
    quantity_in_stock: int


class CreateCheckoutCartOutput(BaseModel):
    """Output schema for create_checkout_cart tool."""

    id: str
    total: float


class ErrorOutput(BaseModel):
    """Schema for error responses."""

    error: str
    retry_after_seconds: int | None = None
