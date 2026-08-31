from decimal import Decimal
from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, Field


class User(BaseModel):
    """
    Модель сущности пользователя User
    """
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    phone_number: str
    is_verified: bool
    bank_account: str
    rating: float = Field(..., description='Рейтинг ппользователя (Float32)')
    password_hash: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    wallet: str


class Seller(BaseModel):
    """
    Модель для сущности продавца Seller
    """
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    seller_name: str
    legal_name: str
    registered_address: str
    registration_number: str

    # LowCardinality поля
    registration_country: str
    verification_status: str

    # Float32 тип данных
    rating: float = Field(..., description='Рейтинг продавца (Float32)')


class Product(BaseModel):
    """
    Модель для сущности продукта Product
    """
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    brand: str # LowCardinality поле
    manufacturer_sku: str


class ProductListing(BaseModel):
    """
    Модель для сущности предложения товара ProductListing
    """
    model_config = ConfigDict(
        from_attributes=True,
        coerce_numbers_to_str=False
        )

    id: int
    product_id: int
    seller_id: int
    price: Decimal = Field(
        ...,
        max_digits=18,
        decimal_places=2
    )

    seller_sku: str
    shown_status: str # LowCardinality поле


class Order(BaseModel):
    """
    Модель для сущности заказа Order
    """
    model_config = ConfigDict(
        from_attributes=True,
        coerce_numbers_to_str=False
        )

    id: int
    user_id: int
    total_amount: Decimal = Field(
        default=0.00,
        max_digits=18,
        decimal_places=2
    )
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class SellerOrder(BaseModel):
    """
    Модель для сущности связи Заказа Order и Продавца Seller
    """
    model_config = ConfigDict(
        from_attributes=True,
        coerce_numbers_to_str=False
        )

    id: int
    order_id: int
    seller_id: int
    subtotal_amount: Decimal = Field(
        ...,
        max_digits=18,
        decimal_places=2
    )


class OrderItem(BaseModel):
    """
    Модель для сущности связи Заказа Order и Предложения товара ProductListing
    """
    model_config = ConfigDict(
        from_attributes=True,
        coerce_numbers_to_str=False
        )

    id: int
    seller_order_id: int
    listing_id: int
    quantity: int
    price_per_item: Decimal = Field(
        ...,
        max_digits=18,
        decimal_places=2
    )