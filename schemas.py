from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AuditLogs(BaseModel):
    user_id: int
    action: str
    entity_type: Optional[str]=None
    entity_id: Optional[Union[int, float]]=None
    old_value: Optional[str]=None
    new_value: Optional[str]=None
    ip_address: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadAuditLogs(BaseModel):
    user_id: int
    action: str
    entity_type: Optional[str]=None
    entity_id: Optional[Union[int, float]]=None
    old_value: Optional[str]=None
    new_value: Optional[str]=None
    ip_address: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class BusinessSettings(BaseModel):
    setting_key: str
    setting_value: Optional[str]=None
    setting_group: Optional[str]=None
    description: Optional[str]=None
    updated_by: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None


class ReadBusinessSettings(BaseModel):
    setting_key: str
    setting_value: Optional[str]=None
    setting_group: Optional[str]=None
    description: Optional[str]=None
    updated_by: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Categories(BaseModel):
    name: str
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadCategories(BaseModel):
    name: str
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Customers(BaseModel):
    name: str
    email: Optional[str]=None
    phone: Optional[str]=None
    total_spend: float
    visit_count: int
    loyalty_points: int
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCustomers(BaseModel):
    name: str
    email: Optional[str]=None
    phone: Optional[str]=None
    total_spend: float
    visit_count: int
    loyalty_points: int
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Discounts(BaseModel):
    code: Optional[str]=None
    description: Optional[str]=None
    discount_type: str
    discount_value: float
    min_order_amount: Optional[float]=None
    is_active: int
    valid_from_dt: Optional[Any]=None
    valid_until_dt: Optional[Any]=None
    usage_limit: Optional[Union[int, float]]=None
    usage_count: int
    created_at_dt: Optional[Any]=None


class ReadDiscounts(BaseModel):
    code: Optional[str]=None
    description: Optional[str]=None
    discount_type: str
    discount_value: float
    min_order_amount: Optional[float]=None
    is_active: int
    valid_from_dt: Optional[Any]=None
    valid_until_dt: Optional[Any]=None
    usage_limit: Optional[Union[int, float]]=None
    usage_count: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class OrderDiscounts(BaseModel):
    order_id: int
    discount_id: int
    applied_value: float
    created_at_dt: Optional[Any]=None


class ReadOrderDiscounts(BaseModel):
    order_id: int
    discount_id: int
    applied_value: float
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class OrderItems(BaseModel):
    order_id: int
    product_id: int
    quantity: int
    unit_price: float
    discount_amount: float
    line_total: float


class ReadOrderItems(BaseModel):
    order_id: int
    product_id: int
    quantity: int
    unit_price: float
    discount_amount: float
    line_total: float
    class Config:
        from_attributes = True


class Orders(BaseModel):
    cashier_id: int
    customer_id: Optional[Union[int, float]]=None
    subtotal: float
    discount_amount: float
    tax_amount: float
    total: float
    payment_method: str
    status: str
    notes: Optional[str]=None
    receipt_number: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadOrders(BaseModel):
    cashier_id: int
    customer_id: Optional[Union[int, float]]=None
    subtotal: float
    discount_amount: float
    tax_amount: float
    total: float
    payment_method: str
    status: str
    notes: Optional[str]=None
    receipt_number: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PaymentMethods(BaseModel):
    name: str
    is_active: int
    display_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadPaymentMethods(BaseModel):
    name: str
    is_active: int
    display_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PaymentSplits(BaseModel):
    order_id: int
    payment_method: str
    amount: float
    reference_number: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadPaymentSplits(BaseModel):
    order_id: int
    payment_method: str
    amount: float
    reference_number: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Products(BaseModel):
    name: str
    sku: str
    category: Optional[str]=None
    price: float
    cost_price: Optional[float]=None
    stock_quantity: int
    low_stock_threshold: int
    image_url: Optional[str]=None
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProducts(BaseModel):
    name: str
    sku: str
    category: Optional[str]=None
    price: float
    cost_price: Optional[float]=None
    stock_quantity: int
    low_stock_threshold: int
    image_url: Optional[str]=None
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Refunds(BaseModel):
    order_id: int
    processed_by: int
    refund_type: str
    refund_amount: float
    reason: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadRefunds(BaseModel):
    order_id: int
    processed_by: int
    refund_type: str
    refund_amount: float
    reason: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StaffShifts(BaseModel):
    user_id: int
    clock_in_dt: Any
    clock_out_dt: Optional[Any]=None
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadStaffShifts(BaseModel):
    user_id: int
    clock_in_dt: Any
    clock_out_dt: Optional[Any]=None
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StockAdjustments(BaseModel):
    product_id: int
    adjusted_by: int
    quantity_before: int
    quantity_after: int
    adjustment_delta: int
    reason: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadStockAdjustments(BaseModel):
    product_id: int
    adjusted_by: int
    quantity_before: int
    quantity_after: int
    adjustment_delta: int
    reason: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TaxRates(BaseModel):
    name: str
    rate: float
    is_default: int
    is_active: int
    created_at_dt: Optional[Any]=None


class ReadTaxRates(BaseModel):
    name: str
    rate: float
    is_default: int
    is_active: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    role: str
    full_name: str
    phone: Optional[str]=None
    avatar_url: Optional[str]=None
    is_active: int
    last_login_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    role: str
    full_name: str
    phone: Optional[str]=None
    avatar_url: Optional[str]=None
    is_active: int
    last_login_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPaymentSplits(BaseModel):
    order_id: int = Field(...)
    payment_method: str = Field(..., max_length=30)
    amount: Any = Field(...)
    reference_number: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPaymentSplitsId(BaseModel):
    id: str = Field(..., max_length=100)
    order_id: int = Field(...)
    payment_method: str = Field(..., max_length=30)
    amount: Any = Field(...)
    reference_number: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    role: str = Field(..., max_length=20)
    full_name: str = Field(..., max_length=100)
    phone: Optional[str]=None
    avatar_url: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    last_login_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    role: str = Field(..., max_length=20)
    full_name: str = Field(..., max_length=100)
    phone: Optional[str]=None
    avatar_url: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    last_login_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAuditLogs(BaseModel):
    user_id: Union[int, float] = Field(...)
    action: str = Field(..., max_length=100)
    entity_type: Optional[str]=None
    entity_id: Optional[Union[int, float]]=None
    old_value: Optional[str]=None
    new_value: Optional[str]=None
    ip_address: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAuditLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    action: str = Field(..., max_length=100)
    entity_type: Optional[str]=None
    entity_id: Optional[Union[int, float]]=None
    old_value: Optional[str]=None
    new_value: Optional[str]=None
    ip_address: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTaxRates(BaseModel):
    name: str = Field(..., max_length=100)
    rate: Any = Field(...)
    is_default: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRefunds(BaseModel):
    order_id: Union[int, float] = Field(...)
    processed_by: Union[int, float] = Field(...)
    refund_type: str = Field(..., max_length=20)
    refund_amount: Any = Field(...)
    reason: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRefundsId(BaseModel):
    id: str = Field(..., max_length=100)
    order_id: Union[int, float] = Field(...)
    processed_by: Union[int, float] = Field(...)
    refund_type: str = Field(..., max_length=20)
    refund_amount: Any = Field(...)
    reason: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStaffShifts(BaseModel):
    user_id: Union[int, float] = Field(...)
    clock_in_dt: str = Field(..., max_length=100)
    clock_out_dt: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStaffShiftsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    clock_in_dt: str = Field(..., max_length=100)
    clock_out_dt: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTaxRatesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    rate: Any = Field(...)
    is_default: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPaymentMethods(BaseModel):
    name: str = Field(..., max_length=50)
    is_active: Union[int, float] = Field(...)
    display_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProducts(BaseModel):
    name: str = Field(..., max_length=150)
    sku: str = Field(..., max_length=80)
    category: Optional[str]=None
    price: Any = Field(...)
    cost_price: Optional[Any]=None
    stock_quantity: Union[int, float] = Field(...)
    low_stock_threshold: Union[int, float] = Field(...)
    image_url: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProductsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=150)
    sku: str = Field(..., max_length=80)
    category: Optional[str]=None
    price: Any = Field(...)
    cost_price: Optional[Any]=None
    stock_quantity: Union[int, float] = Field(...)
    low_stock_threshold: Union[int, float] = Field(...)
    image_url: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostOrderItems(BaseModel):
    order_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    quantity: Union[int, float] = Field(...)
    unit_price: Any = Field(...)
    discount_amount: Any = Field(...)
    line_total: Any = Field(...)

    class Config:
        from_attributes = True



class PutOrderItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    order_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    quantity: Union[int, float] = Field(...)
    unit_price: Any = Field(...)
    discount_amount: Any = Field(...)
    line_total: Any = Field(...)

    class Config:
        from_attributes = True



class PostOrderDiscounts(BaseModel):
    order_id: Union[int, float] = Field(...)
    discount_id: Union[int, float] = Field(...)
    applied_value: Any = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutOrderDiscountsId(BaseModel):
    id: str = Field(..., max_length=100)
    order_id: Union[int, float] = Field(...)
    discount_id: Union[int, float] = Field(...)
    applied_value: Any = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDiscounts(BaseModel):
    code: Optional[str]=None
    description: Optional[str]=None
    discount_type: str = Field(..., max_length=20)
    discount_value: Any = Field(...)
    min_order_amount: Optional[Any]=None
    is_active: Union[int, float] = Field(...)
    valid_from_dt: Optional[str]=None
    valid_until_dt: Optional[str]=None
    usage_limit: Optional[Union[int, float]]=None
    usage_count: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDiscountsId(BaseModel):
    id: str = Field(..., max_length=100)
    code: Optional[str]=None
    description: Optional[str]=None
    discount_type: str = Field(..., max_length=20)
    discount_value: Any = Field(...)
    min_order_amount: Optional[Any]=None
    is_active: Union[int, float] = Field(...)
    valid_from_dt: Optional[str]=None
    valid_until_dt: Optional[str]=None
    usage_limit: Optional[Union[int, float]]=None
    usage_count: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPaymentMethodsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=50)
    is_active: Union[int, float] = Field(...)
    display_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostBusinessSettings(BaseModel):
    setting_key: str = Field(..., max_length=100)
    setting_value: Optional[str]=None
    setting_group: Optional[str]=None
    description: Optional[str]=None
    updated_by: Optional[Union[int, float]]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCustomers(BaseModel):
    name: str = Field(..., max_length=100)
    email: Optional[str]=None
    phone: Optional[str]=None
    total_spend: Any = Field(...)
    visit_count: Union[int, float] = Field(...)
    loyalty_points: Union[int, float] = Field(...)
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCustomersId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    email: Optional[str]=None
    phone: Optional[str]=None
    total_spend: Any = Field(...)
    visit_count: Union[int, float] = Field(...)
    loyalty_points: Union[int, float] = Field(...)
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostOrders(BaseModel):
    cashier_id: Union[int, float] = Field(...)
    customer_id: Optional[Union[int, float]]=None
    subtotal: Any = Field(...)
    discount_amount: Any = Field(...)
    tax_amount: Any = Field(...)
    total: Any = Field(...)
    payment_method: str = Field(..., max_length=30)
    status: str = Field(..., max_length=20)
    notes: Optional[str]=None
    receipt_number: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutOrdersId(BaseModel):
    id: str = Field(..., max_length=100)
    cashier_id: Union[int, float] = Field(...)
    customer_id: Optional[Union[int, float]]=None
    subtotal: Any = Field(...)
    discount_amount: Any = Field(...)
    tax_amount: Any = Field(...)
    total: Any = Field(...)
    payment_method: str = Field(..., max_length=30)
    status: str = Field(..., max_length=20)
    notes: Optional[str]=None
    receipt_number: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBusinessSettingsId(BaseModel):
    id: str = Field(..., max_length=100)
    setting_key: str = Field(..., max_length=100)
    setting_value: Optional[str]=None
    setting_group: Optional[str]=None
    description: Optional[str]=None
    updated_by: Optional[Union[int, float]]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStockAdjustments(BaseModel):
    product_id: Union[int, float] = Field(...)
    adjusted_by: Union[int, float] = Field(...)
    quantity_before: Union[int, float] = Field(...)
    quantity_after: Union[int, float] = Field(...)
    adjustment_delta: Union[int, float] = Field(...)
    reason: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStockAdjustmentsId(BaseModel):
    id: str = Field(..., max_length=100)
    product_id: Union[int, float] = Field(...)
    adjusted_by: Union[int, float] = Field(...)
    quantity_before: Union[int, float] = Field(...)
    quantity_after: Union[int, float] = Field(...)
    adjustment_delta: Union[int, float] = Field(...)
    reason: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCategories(BaseModel):
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetPaymentSplitsIdQueryParams(BaseModel):
    """Query parameter validation for get_payment_splits_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAuditLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_audit_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTaxRatesIdQueryParams(BaseModel):
    """Query parameter validation for get_tax_rates_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRefundsIdQueryParams(BaseModel):
    """Query parameter validation for get_refunds_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRefundsIdQueryParams(BaseModel):
    """Query parameter validation for delete_refunds_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStaffShiftsIdQueryParams(BaseModel):
    """Query parameter validation for get_staff_shifts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTaxRatesIdQueryParams(BaseModel):
    """Query parameter validation for delete_tax_rates_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPaymentMethodsIdQueryParams(BaseModel):
    """Query parameter validation for get_payment_methods_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePaymentSplitsIdQueryParams(BaseModel):
    """Query parameter validation for delete_payment_splits_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProductsIdQueryParams(BaseModel):
    """Query parameter validation for get_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAuditLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_audit_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductsIdQueryParams(BaseModel):
    """Query parameter validation for delete_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOrderItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_order_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOrderItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_order_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOrderDiscountsIdQueryParams(BaseModel):
    """Query parameter validation for get_order_discounts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOrderDiscountsIdQueryParams(BaseModel):
    """Query parameter validation for delete_order_discounts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDiscountsIdQueryParams(BaseModel):
    """Query parameter validation for get_discounts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePaymentMethodsIdQueryParams(BaseModel):
    """Query parameter validation for delete_payment_methods_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDiscountsIdQueryParams(BaseModel):
    """Query parameter validation for delete_discounts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStaffShiftsIdQueryParams(BaseModel):
    """Query parameter validation for delete_staff_shifts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBusinessSettingsIdQueryParams(BaseModel):
    """Query parameter validation for get_business_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCustomersIdQueryParams(BaseModel):
    """Query parameter validation for get_customers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCustomersIdQueryParams(BaseModel):
    """Query parameter validation for delete_customers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOrdersIdQueryParams(BaseModel):
    """Query parameter validation for get_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOrdersIdQueryParams(BaseModel):
    """Query parameter validation for delete_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStockAdjustmentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_stock_adjustments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBusinessSettingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_business_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStockAdjustmentsIdQueryParams(BaseModel):
    """Query parameter validation for get_stock_adjustments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
