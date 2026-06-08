from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AuditLogs(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    action = Column(String)
    entity_type = Column(String, nullable=True)
    entity_id = Column(Integer, nullable=True)
    old_value = Column(String, nullable=True)
    new_value = Column(String, nullable=True)
    ip_address = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class BusinessSettings(Base):
    __tablename__ = "business_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    setting_key = Column(String)
    setting_value = Column(String, nullable=True)
    setting_group = Column(String, nullable=True)
    description = Column(String, nullable=True)
    updated_by = Column(Integer, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Categories(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    description = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Customers(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    email = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    total_spend = Column(Float)
    visit_count = Column(Integer)
    loyalty_points = Column(Integer)
    notes = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Discounts(Base):
    __tablename__ = "discounts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String, nullable=True)
    description = Column(String, nullable=True)
    discount_type = Column(String)
    discount_value = Column(Float)
    min_order_amount = Column(Float, nullable=True)
    is_active = Column(Integer)
    valid_from_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    valid_until_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    usage_limit = Column(Integer, nullable=True)
    usage_count = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class OrderDiscounts(Base):
    __tablename__ = "order_discounts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer)
    discount_id = Column(Integer)
    applied_value = Column(Float)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class OrderItems(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer)
    product_id = Column(Integer)
    quantity = Column(Integer)
    unit_price = Column(Float)
    discount_amount = Column(Float)
    line_total = Column(Float)


class Orders(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, autoincrement=True)
    cashier_id = Column(Integer)
    customer_id = Column(Integer, nullable=True)
    subtotal = Column(Float)
    discount_amount = Column(Float)
    tax_amount = Column(Float)
    total = Column(Float)
    payment_method = Column(String)
    status = Column(String)
    notes = Column(String, nullable=True)
    receipt_number = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PaymentMethods(Base):
    __tablename__ = "payment_methods"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    is_active = Column(Integer)
    display_order = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PaymentSplits(Base):
    __tablename__ = "payment_splits"

    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer)
    payment_method = Column(String)
    amount = Column(Float)
    reference_number = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Products(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    sku = Column(String)
    category = Column(String, nullable=True)
    price = Column(Float)
    cost_price = Column(Float, nullable=True)
    stock_quantity = Column(Integer)
    low_stock_threshold = Column(Integer)
    image_url = Column(String, nullable=True)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Refunds(Base):
    __tablename__ = "refunds"

    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer)
    processed_by = Column(Integer)
    refund_type = Column(String)
    refund_amount = Column(Float)
    reason = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StaffShifts(Base):
    __tablename__ = "staff_shifts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    clock_in_dt = Column(DateTime, server_default=text_sql("now()"))
    clock_out_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    notes = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StockAdjustments(Base):
    __tablename__ = "stock_adjustments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(Integer)
    adjusted_by = Column(Integer)
    quantity_before = Column(Integer)
    quantity_after = Column(Integer)
    adjustment_delta = Column(Integer)
    reason = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class TaxRates(Base):
    __tablename__ = "tax_rates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    rate = Column(Float)
    is_default = Column(Integer)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserProfiles(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    role = Column(String)
    full_name = Column(String)
    phone = Column(String, nullable=True)
    avatar_url = Column(String, nullable=True)
    is_active = Column(Integer)
    last_login_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


