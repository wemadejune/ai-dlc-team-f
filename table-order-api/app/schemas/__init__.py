from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


# Common
class ErrorResponse(BaseModel):
    error_code: str
    message: str
    detail: dict = {}


# Auth
class SignupRequest(BaseModel):
    store_name: str = Field(min_length=1, max_length=100)
    username: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=1)


class SignupResponse(BaseModel):
    store_id: UUID
    store_name: str
    admin_user_id: UUID
    username: str


class AdminLoginRequest(BaseModel):
    store_name: str
    password: str


class AdminLoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    store_id: UUID


class TableAuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    table_id: UUID


class TableAuthRequest(BaseModel):
    store_id: UUID
    table_number: int
    password: str


# Table
class TableSetupRequest(BaseModel):
    table_number: int = Field(ge=1)
    password: str = Field(min_length=1)


class TableResponse(BaseModel):
    id: UUID
    store_id: UUID
    table_number: int
    current_session_id: UUID | None = None

    class Config:
        from_attributes = True


class TableMoveRequest(BaseModel):
    to_table_id: UUID


# Category
class CategoryCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    display_order: int = 0


class CategoryUpdateRequest(BaseModel):
    name: str | None = None
    display_order: int | None = None


class CategoryResponse(BaseModel):
    id: UUID
    store_id: UUID
    name: str
    display_order: int
    is_default: bool

    class Config:
        from_attributes = True


# Menu
class MenuCreateRequest(BaseModel):
    category_id: UUID
    name: str = Field(min_length=1, max_length=100)
    price: int = Field(ge=0)
    description: str | None = None


class MenuUpdateRequest(BaseModel):
    category_id: UUID | None = None
    name: str | None = None
    price: int | None = Field(default=None, ge=0)
    description: str | None = None


class MenuResponse(BaseModel):
    id: UUID
    store_id: UUID
    category_id: UUID
    name: str
    price: int
    description: str | None = None
    image_path: str | None = None
    is_recommended: bool
    recommended_order: int | None = None
    display_order: int
    is_sold_out: bool

    class Config:
        from_attributes = True


class MenuRecommendRequest(BaseModel):
    is_recommended: bool
    order: int | None = None


class MenuDisplayOrderRequest(BaseModel):
    display_order: int


class MenuSoldOutRequest(BaseModel):
    is_sold_out: bool


# Order
class OrderItemRequest(BaseModel):
    menu_id: UUID
    quantity: int = Field(ge=1)


class OrderCreateRequest(BaseModel):
    store_id: UUID
    table_id: UUID
    session_id: UUID | None = None
    items: list[OrderItemRequest] = Field(min_length=1)


class OrderItemResponse(BaseModel):
    id: UUID
    menu_id: UUID
    menu_name: str
    quantity: int
    unit_price: int
    status: str

    class Config:
        from_attributes = True


class OrderResponse(BaseModel):
    id: UUID
    store_id: UUID
    table_id: UUID
    session_id: UUID
    order_number: int
    status: str
    total_amount: int
    created_at: datetime
    items: list[OrderItemResponse] = []

    class Config:
        from_attributes = True


class OrderItemStatusRequest(BaseModel):
    status: str = Field(pattern="^(pending|preparing|completed)$")


class OrderHistoryItemResponse(BaseModel):
    id: UUID
    order_number: int
    menu_name: str
    quantity: int
    unit_price: int
    order_total: int
    ordered_at: datetime

    class Config:
        from_attributes = True


class OrderHistoryGroupResponse(BaseModel):
    id: UUID
    store_id: UUID
    table_id: UUID
    session_id: UUID
    total_amount: int
    session_started_at: datetime
    session_ended_at: datetime
    items: list[OrderHistoryItemResponse] = []

    class Config:
        from_attributes = True


# Call
class CallCreateRequest(BaseModel):
    store_id: UUID
    table_id: UUID
    session_id: UUID


class CallResponse(BaseModel):
    id: UUID
    store_id: UUID
    table_id: UUID
    session_id: UUID
    status: str
    called_at: datetime
    confirmed_at: datetime | None = None

    class Config:
        from_attributes = True
