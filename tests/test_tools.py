"""Tests for cartcom-mcp tool input schemas."""

import pytest
from pydantic import ValidationError

from cartcom_mcp.schemas import (
    ListStoreProductsInput,
    CreateStoreProductInput,
    ListStoreOrdersInput,
    GetVariantInventoryInput,
    CreateCheckoutCartInput,
)


class TestListStoreProductsInput:
    def test_defaults(self):
        inp = ListStoreProductsInput()
        assert inp.page == 1
        assert inp.count == 100

    def test_pagination(self):
        inp = ListStoreProductsInput(page=2, count=50)
        assert inp.page == 2
        assert inp.count == 50

    def test_page_below_minimum_rejected(self):
        with pytest.raises(ValidationError):
            ListStoreProductsInput(page=0)

    def test_count_above_maximum_rejected(self):
        with pytest.raises(ValidationError):
            ListStoreProductsInput(count=500)


class TestCreateStoreProductInput:
    def test_requires_all_fields(self):
        with pytest.raises(ValidationError):
            CreateStoreProductInput()

    def test_full_input(self):
        inp = CreateStoreProductInput(
            item_name="Premium Leather Shoes",
            item_number="shoes-01",
            price=120.00,
        )
        assert inp.item_name == "Premium Leather Shoes"
        assert inp.price == 120.00

    def test_negative_price_rejected(self):
        with pytest.raises(ValidationError):
            CreateStoreProductInput(
                item_name="Bad Product",
                item_number="bad-01",
                price=-10.0,
            )


class TestListStoreOrdersInput:
    def test_defaults(self):
        inp = ListStoreOrdersInput()
        assert inp.page == 1
        assert inp.count == 100

    def test_pagination(self):
        inp = ListStoreOrdersInput(page=3, count=25)
        assert inp.page == 3


class TestGetVariantInventoryInput:
    def test_requires_product_id(self):
        with pytest.raises(ValidationError):
            GetVariantInventoryInput()

    def test_valid_input(self):
        inp = GetVariantInventoryInput(product_id=4059)
        assert inp.product_id == 4059


class TestCreateCheckoutCartInput:
    def test_requires_core_fields(self):
        with pytest.raises(ValidationError):
            CreateCheckoutCartInput()

    def test_minimal_input(self):
        inp = CreateCheckoutCartInput(
            customer_email="jane@example.com",
            product_id=4059,
            quantity=1,
        )
        assert inp.customer_email == "jane@example.com"
        assert inp.quantity == 1

    def test_default_quantity(self):
        inp = CreateCheckoutCartInput(
            customer_email="jane@example.com",
            product_id=4059,
        )
        assert inp.quantity == 1

    def test_invalid_email_rejected(self):
        with pytest.raises(ValidationError):
            CreateCheckoutCartInput(
                customer_email="not-an-email",
                product_id=4059,
                quantity=1,
            )

    def test_quantity_below_minimum_rejected(self):
        with pytest.raises(ValidationError):
            CreateCheckoutCartInput(
                customer_email="jane@example.com",
                product_id=4059,
                quantity=0,
            )
