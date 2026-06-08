from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJjb25uZWN0bWM1ODNAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiYzY2MjVlNTVhNzBhNGIzZmIyNTUzYTAwN2FlOTIzNjciLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjExNCIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAibWF5c29uX3VzZXI0MDkzMiIsICJzaWdudXBfcXVlc3Rpb24iOiAwLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MTU2MzA2MCwgImV4cGlyeV90aW1lIjogMTc4MTU2MzA2MH0RYpVVQrO-4miRZMuJ3GMuhPYKnJjG8-K4KYQaCBbybTVnUyqIFNCZfsZqcIkNE4TWQsovlyovdJY9irO_QMIK",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_ee880e08a5844156bd50761916c0b07b",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """EjL-fMHRCi3bFp_WKIwu3y3Q3P6HAs0IP3UgfbgWMzE="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_tax_rates(
    request: Request,
    db: Session,
):

    query = db.query(models.TaxRates)

    tax_rates_all = query.all()
    tax_rates_all = (
        [new_data.to_dict() for new_data in tax_rates_all]
        if tax_rates_all
        else tax_rates_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tax_rates_all": tax_rates_all},
    }
    return res


async def get_refunds(
    request: Request,
    db: Session,
):

    query = db.query(models.Refunds)

    refunds_all = query.all()
    refunds_all = (
        [new_data.to_dict() for new_data in refunds_all] if refunds_all else refunds_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"refunds_all": refunds_all},
    }
    return res


async def get_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.Categories)

    categories_all = query.all()
    categories_all = (
        [new_data.to_dict() for new_data in categories_all]
        if categories_all
        else categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_all": categories_all},
    }
    return res


async def get_payment_splits(
    request: Request,
    db: Session,
):

    query = db.query(models.PaymentSplits)

    payment_splits_all = query.all()
    payment_splits_all = (
        [new_data.to_dict() for new_data in payment_splits_all]
        if payment_splits_all
        else payment_splits_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payment_splits_all": payment_splits_all},
    }
    return res


async def get_payment_splits_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PaymentSplits)
    query = query.filter(and_(models.PaymentSplits.id == id))

    payment_splits_one = query.first()

    payment_splits_one = (
        (
            payment_splits_one.to_dict()
            if hasattr(payment_splits_one, "to_dict")
            else vars(payment_splits_one)
        )
        if payment_splits_one
        else payment_splits_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payment_splits_one": payment_splits_one},
    }
    return res


async def post_payment_splits(
    request: Request,
    db: Session,
    raw_data: schemas.PostPaymentSplits,
):
    order_id: Union[int, float] = raw_data.order_id
    payment_method: str = raw_data.payment_method
    amount: float = raw_data.amount
    reference_number: str = raw_data.reference_number
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "amount": amount,
        "order_id": order_id,
        "created_at_dt": created_at_dt,
        "payment_method": payment_method,
        "reference_number": reference_number,
    }
    new_payment_splits = models.PaymentSplits(**record_to_be_added)
    db.add(new_payment_splits)
    db.commit()
    db.refresh(new_payment_splits)
    payment_splits_inserted_record = new_payment_splits.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payment_splits_inserted_record": payment_splits_inserted_record},
    }
    return res


async def put_payment_splits_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPaymentSplitsId,
):
    id: str = raw_data.id
    order_id: Union[int, float] = raw_data.order_id
    payment_method: str = raw_data.payment_method
    amount: float = raw_data.amount
    reference_number: str = raw_data.reference_number
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PaymentSplits)
    query = query.filter(and_(models.PaymentSplits.id == id))
    payment_splits_edited_record = query.first()

    if payment_splits_edited_record:
        for key, value in {
            "id": id,
            "amount": amount,
            "order_id": order_id,
            "created_at_dt": created_at_dt,
            "payment_method": payment_method,
            "reference_number": reference_number,
        }.items():
            setattr(payment_splits_edited_record, key, value)

        db.commit()

        db.refresh(payment_splits_edited_record)

        payment_splits_edited_record = (
            payment_splits_edited_record.to_dict()
            if hasattr(payment_splits_edited_record, "to_dict")
            else vars(payment_splits_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payment_splits_edited_record": payment_splits_edited_record},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def get_business_settings(
    request: Request,
    db: Session,
):

    query = db.query(models.BusinessSettings)

    business_settings_all = query.all()
    business_settings_all = (
        [new_data.to_dict() for new_data in business_settings_all]
        if business_settings_all
        else business_settings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"business_settings_all": business_settings_all},
    }
    return res


async def get_order_items(
    request: Request,
    db: Session,
):

    query = db.query(models.OrderItems)

    order_items_all = query.all()
    order_items_all = (
        [new_data.to_dict() for new_data in order_items_all]
        if order_items_all
        else order_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_all": order_items_all},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    role: str = raw_data.role
    full_name: str = raw_data.full_name
    phone: str = raw_data.phone
    avatar_url: str = raw_data.avatar_url
    is_active: Union[int, float] = raw_data.is_active
    last_login_dt: str = convert_to_datetime(raw_data.last_login_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "role": role,
        "phone": phone,
        "user_id": user_id,
        "full_name": full_name,
        "is_active": is_active,
        "avatar_url": avatar_url,
        "created_at_dt": created_at_dt,
        "last_login_dt": last_login_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    role: str = raw_data.role
    full_name: str = raw_data.full_name
    phone: str = raw_data.phone
    avatar_url: str = raw_data.avatar_url
    is_active: Union[int, float] = raw_data.is_active
    last_login_dt: str = convert_to_datetime(raw_data.last_login_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "phone": phone,
            "user_id": user_id,
            "full_name": full_name,
            "is_active": is_active,
            "avatar_url": avatar_url,
            "created_at_dt": created_at_dt,
            "last_login_dt": last_login_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def get_audit_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.AuditLogs)

    audit_logs_all = query.all()
    audit_logs_all = (
        [new_data.to_dict() for new_data in audit_logs_all]
        if audit_logs_all
        else audit_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_all": audit_logs_all},
    }
    return res


async def get_audit_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AuditLogs)
    query = query.filter(and_(models.AuditLogs.id == id))

    audit_logs_one = query.first()

    audit_logs_one = (
        (
            audit_logs_one.to_dict()
            if hasattr(audit_logs_one, "to_dict")
            else vars(audit_logs_one)
        )
        if audit_logs_one
        else audit_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_one": audit_logs_one},
    }
    return res


async def post_audit_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostAuditLogs,
):
    user_id: Union[int, float] = raw_data.user_id
    action: str = raw_data.action
    entity_type: str = raw_data.entity_type
    entity_id: Union[int, float] = raw_data.entity_id
    old_value: str = raw_data.old_value
    new_value: str = raw_data.new_value
    ip_address: str = raw_data.ip_address
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "action": action,
        "user_id": user_id,
        "entity_id": entity_id,
        "new_value": new_value,
        "old_value": old_value,
        "ip_address": ip_address,
        "entity_type": entity_type,
        "created_at_dt": created_at_dt,
    }
    new_audit_logs = models.AuditLogs(**record_to_be_added)
    db.add(new_audit_logs)
    db.commit()
    db.refresh(new_audit_logs)
    audit_logs_inserted_record = new_audit_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_inserted_record": audit_logs_inserted_record},
    }
    return res


async def put_audit_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAuditLogsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    action: str = raw_data.action
    entity_type: str = raw_data.entity_type
    entity_id: Union[int, float] = raw_data.entity_id
    old_value: str = raw_data.old_value
    new_value: str = raw_data.new_value
    ip_address: str = raw_data.ip_address
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AuditLogs)
    query = query.filter(and_(models.AuditLogs.id == id))
    audit_logs_edited_record = query.first()

    if audit_logs_edited_record:
        for key, value in {
            "id": id,
            "action": action,
            "user_id": user_id,
            "entity_id": entity_id,
            "new_value": new_value,
            "old_value": old_value,
            "ip_address": ip_address,
            "entity_type": entity_type,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(audit_logs_edited_record, key, value)

        db.commit()

        db.refresh(audit_logs_edited_record)

        audit_logs_edited_record = (
            audit_logs_edited_record.to_dict()
            if hasattr(audit_logs_edited_record, "to_dict")
            else vars(audit_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_edited_record": audit_logs_edited_record},
    }
    return res


async def get_tax_rates_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TaxRates)
    query = query.filter(and_(models.TaxRates.id == id))

    tax_rates_one = query.first()

    tax_rates_one = (
        (
            tax_rates_one.to_dict()
            if hasattr(tax_rates_one, "to_dict")
            else vars(tax_rates_one)
        )
        if tax_rates_one
        else tax_rates_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tax_rates_one": tax_rates_one},
    }
    return res


async def post_tax_rates(
    request: Request,
    db: Session,
    raw_data: schemas.PostTaxRates,
):
    name: str = raw_data.name
    rate: float = raw_data.rate
    is_default: Union[int, float] = raw_data.is_default
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "rate": rate,
        "is_active": is_active,
        "is_default": is_default,
        "created_at_dt": created_at_dt,
    }
    new_tax_rates = models.TaxRates(**record_to_be_added)
    db.add(new_tax_rates)
    db.commit()
    db.refresh(new_tax_rates)
    tax_rates_inserted_record = new_tax_rates.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tax_rates_inserted_record": tax_rates_inserted_record},
    }
    return res


async def get_refunds_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Refunds)
    query = query.filter(and_(models.Refunds.id == id))

    refunds_one = query.first()

    refunds_one = (
        (
            refunds_one.to_dict()
            if hasattr(refunds_one, "to_dict")
            else vars(refunds_one)
        )
        if refunds_one
        else refunds_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"refunds_one": refunds_one},
    }
    return res


async def post_refunds(
    request: Request,
    db: Session,
    raw_data: schemas.PostRefunds,
):
    order_id: Union[int, float] = raw_data.order_id
    processed_by: Union[int, float] = raw_data.processed_by
    refund_type: str = raw_data.refund_type
    refund_amount: float = raw_data.refund_amount
    reason: str = raw_data.reason
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "reason": reason,
        "order_id": order_id,
        "refund_type": refund_type,
        "processed_by": processed_by,
        "created_at_dt": created_at_dt,
        "refund_amount": refund_amount,
    }
    new_refunds = models.Refunds(**record_to_be_added)
    db.add(new_refunds)
    db.commit()
    db.refresh(new_refunds)
    refunds_inserted_record = new_refunds.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"refunds_inserted_record": refunds_inserted_record},
    }
    return res


async def put_refunds_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRefundsId,
):
    id: str = raw_data.id
    order_id: Union[int, float] = raw_data.order_id
    processed_by: Union[int, float] = raw_data.processed_by
    refund_type: str = raw_data.refund_type
    refund_amount: float = raw_data.refund_amount
    reason: str = raw_data.reason
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Refunds)
    query = query.filter(and_(models.Refunds.id == id))
    refunds_edited_record = query.first()

    if refunds_edited_record:
        for key, value in {
            "id": id,
            "reason": reason,
            "order_id": order_id,
            "refund_type": refund_type,
            "processed_by": processed_by,
            "created_at_dt": created_at_dt,
            "refund_amount": refund_amount,
        }.items():
            setattr(refunds_edited_record, key, value)

        db.commit()

        db.refresh(refunds_edited_record)

        refunds_edited_record = (
            refunds_edited_record.to_dict()
            if hasattr(refunds_edited_record, "to_dict")
            else vars(refunds_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"refunds_edited_record": refunds_edited_record},
    }
    return res


async def delete_refunds_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Refunds)
    query = query.filter(and_(models.Refunds.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        refunds_deleted = record_to_delete.to_dict()
    else:
        refunds_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"refunds_deleted": refunds_deleted},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_staff_shifts(
    request: Request,
    db: Session,
):

    query = db.query(models.StaffShifts)

    staff_shifts_all = query.all()
    staff_shifts_all = (
        [new_data.to_dict() for new_data in staff_shifts_all]
        if staff_shifts_all
        else staff_shifts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"staff_shifts_all": staff_shifts_all},
    }
    return res


async def get_staff_shifts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StaffShifts)
    query = query.filter(and_(models.StaffShifts.id == id))

    staff_shifts_one = query.first()

    staff_shifts_one = (
        (
            staff_shifts_one.to_dict()
            if hasattr(staff_shifts_one, "to_dict")
            else vars(staff_shifts_one)
        )
        if staff_shifts_one
        else staff_shifts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"staff_shifts_one": staff_shifts_one},
    }
    return res


async def post_staff_shifts(
    request: Request,
    db: Session,
    raw_data: schemas.PostStaffShifts,
):
    user_id: Union[int, float] = raw_data.user_id
    clock_in_dt: str = convert_to_datetime(raw_data.clock_in_dt)
    clock_out_dt: str = convert_to_datetime(raw_data.clock_out_dt)
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "notes": notes,
        "user_id": user_id,
        "clock_in_dt": clock_in_dt,
        "clock_out_dt": clock_out_dt,
        "created_at_dt": created_at_dt,
    }
    new_staff_shifts = models.StaffShifts(**record_to_be_added)
    db.add(new_staff_shifts)
    db.commit()
    db.refresh(new_staff_shifts)
    staff_shifts_inserted_record = new_staff_shifts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"staff_shifts_inserted_record": staff_shifts_inserted_record},
    }
    return res


async def put_staff_shifts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStaffShiftsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    clock_in_dt: str = convert_to_datetime(raw_data.clock_in_dt)
    clock_out_dt: str = convert_to_datetime(raw_data.clock_out_dt)
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StaffShifts)
    query = query.filter(and_(models.StaffShifts.id == id))
    staff_shifts_edited_record = query.first()

    if staff_shifts_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "user_id": user_id,
            "clock_in_dt": clock_in_dt,
            "clock_out_dt": clock_out_dt,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(staff_shifts_edited_record, key, value)

        db.commit()

        db.refresh(staff_shifts_edited_record)

        staff_shifts_edited_record = (
            staff_shifts_edited_record.to_dict()
            if hasattr(staff_shifts_edited_record, "to_dict")
            else vars(staff_shifts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"staff_shifts_edited_record": staff_shifts_edited_record},
    }
    return res


async def put_tax_rates_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTaxRatesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    rate: float = raw_data.rate
    is_default: Union[int, float] = raw_data.is_default
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.TaxRates)
    query = query.filter(and_(models.TaxRates.id == id))
    tax_rates_edited_record = query.first()

    if tax_rates_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "rate": rate,
            "is_active": is_active,
            "is_default": is_default,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(tax_rates_edited_record, key, value)

        db.commit()

        db.refresh(tax_rates_edited_record)

        tax_rates_edited_record = (
            tax_rates_edited_record.to_dict()
            if hasattr(tax_rates_edited_record, "to_dict")
            else vars(tax_rates_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tax_rates_edited_record": tax_rates_edited_record},
    }
    return res


async def delete_tax_rates_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TaxRates)
    query = query.filter(and_(models.TaxRates.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        tax_rates_deleted = record_to_delete.to_dict()
    else:
        tax_rates_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tax_rates_deleted": tax_rates_deleted},
    }
    return res


async def get_payment_methods(
    request: Request,
    db: Session,
):

    query = db.query(models.PaymentMethods)

    payment_methods_all = query.all()
    payment_methods_all = (
        [new_data.to_dict() for new_data in payment_methods_all]
        if payment_methods_all
        else payment_methods_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payment_methods_all": payment_methods_all},
    }
    return res


async def get_payment_methods_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PaymentMethods)
    query = query.filter(and_(models.PaymentMethods.id == id))

    payment_methods_one = query.first()

    payment_methods_one = (
        (
            payment_methods_one.to_dict()
            if hasattr(payment_methods_one, "to_dict")
            else vars(payment_methods_one)
        )
        if payment_methods_one
        else payment_methods_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payment_methods_one": payment_methods_one},
    }
    return res


async def post_payment_methods(
    request: Request,
    db: Session,
    raw_data: schemas.PostPaymentMethods,
):
    name: str = raw_data.name
    is_active: Union[int, float] = raw_data.is_active
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "is_active": is_active,
        "created_at_dt": created_at_dt,
        "display_order": display_order,
    }
    new_payment_methods = models.PaymentMethods(**record_to_be_added)
    db.add(new_payment_methods)
    db.commit()
    db.refresh(new_payment_methods)
    payment_methods_inserted_record = new_payment_methods.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payment_methods_inserted_record": payment_methods_inserted_record},
    }
    return res


async def delete_payment_splits_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PaymentSplits)
    query = query.filter(and_(models.PaymentSplits.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        payment_splits_deleted = record_to_delete.to_dict()
    else:
        payment_splits_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payment_splits_deleted": payment_splits_deleted},
    }
    return res


async def get_products(
    request: Request,
    db: Session,
):

    query = db.query(models.Products)

    products_all = query.all()
    products_all = (
        [new_data.to_dict() for new_data in products_all]
        if products_all
        else products_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_all": products_all},
    }
    return res


async def get_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))

    products_one = query.first()

    products_one = (
        (
            products_one.to_dict()
            if hasattr(products_one, "to_dict")
            else vars(products_one)
        )
        if products_one
        else products_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_one": products_one},
    }
    return res


async def post_products(
    request: Request,
    db: Session,
    raw_data: schemas.PostProducts,
):
    name: str = raw_data.name
    sku: str = raw_data.sku
    category: str = raw_data.category
    price: float = raw_data.price
    cost_price: float = raw_data.cost_price
    stock_quantity: Union[int, float] = raw_data.stock_quantity
    low_stock_threshold: Union[int, float] = raw_data.low_stock_threshold
    image_url: str = raw_data.image_url
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "sku": sku,
        "name": name,
        "price": price,
        "category": category,
        "image_url": image_url,
        "is_active": is_active,
        "cost_price": cost_price,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "stock_quantity": stock_quantity,
        "low_stock_threshold": low_stock_threshold,
    }
    new_products = models.Products(**record_to_be_added)
    db.add(new_products)
    db.commit()
    db.refresh(new_products)
    products_inserted_record = new_products.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_inserted_record": products_inserted_record},
    }
    return res


async def delete_audit_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AuditLogs)
    query = query.filter(and_(models.AuditLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        audit_logs_deleted = record_to_delete.to_dict()
    else:
        audit_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_deleted": audit_logs_deleted},
    }
    return res


async def put_products_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    sku: str = raw_data.sku
    category: str = raw_data.category
    price: float = raw_data.price
    cost_price: float = raw_data.cost_price
    stock_quantity: Union[int, float] = raw_data.stock_quantity
    low_stock_threshold: Union[int, float] = raw_data.low_stock_threshold
    image_url: str = raw_data.image_url
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))
    products_edited_record = query.first()

    if products_edited_record:
        for key, value in {
            "id": id,
            "sku": sku,
            "name": name,
            "price": price,
            "category": category,
            "image_url": image_url,
            "is_active": is_active,
            "cost_price": cost_price,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "stock_quantity": stock_quantity,
            "low_stock_threshold": low_stock_threshold,
        }.items():
            setattr(products_edited_record, key, value)

        db.commit()

        db.refresh(products_edited_record)

        products_edited_record = (
            products_edited_record.to_dict()
            if hasattr(products_edited_record, "to_dict")
            else vars(products_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_edited_record": products_edited_record},
    }
    return res


async def delete_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        products_deleted = record_to_delete.to_dict()
    else:
        products_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_deleted": products_deleted},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """EjL-fMHRCi3bFp_WKIwu3y3Q3P6HAs0IP3UgfbgWMzE="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_order_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OrderItems)
    query = query.filter(and_(models.OrderItems.id == id))

    order_items_one = query.first()

    order_items_one = (
        (
            order_items_one.to_dict()
            if hasattr(order_items_one, "to_dict")
            else vars(order_items_one)
        )
        if order_items_one
        else order_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_one": order_items_one},
    }
    return res


async def post_order_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostOrderItems,
):
    order_id: Union[int, float] = raw_data.order_id
    product_id: Union[int, float] = raw_data.product_id
    quantity: Union[int, float] = raw_data.quantity
    unit_price: float = raw_data.unit_price
    discount_amount: float = raw_data.discount_amount
    line_total: float = raw_data.line_total

    record_to_be_added = {
        "order_id": order_id,
        "quantity": quantity,
        "line_total": line_total,
        "product_id": product_id,
        "unit_price": unit_price,
        "discount_amount": discount_amount,
    }
    new_order_items = models.OrderItems(**record_to_be_added)
    db.add(new_order_items)
    db.commit()
    db.refresh(new_order_items)
    order_items_inserted_record = new_order_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_inserted_record": order_items_inserted_record},
    }
    return res


async def put_order_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOrderItemsId,
):
    id: str = raw_data.id
    order_id: Union[int, float] = raw_data.order_id
    product_id: Union[int, float] = raw_data.product_id
    quantity: Union[int, float] = raw_data.quantity
    unit_price: float = raw_data.unit_price
    discount_amount: float = raw_data.discount_amount
    line_total: float = raw_data.line_total

    query = db.query(models.OrderItems)
    query = query.filter(and_(models.OrderItems.id == id))
    order_items_edited_record = query.first()

    if order_items_edited_record:
        for key, value in {
            "id": id,
            "order_id": order_id,
            "quantity": quantity,
            "line_total": line_total,
            "product_id": product_id,
            "unit_price": unit_price,
            "discount_amount": discount_amount,
        }.items():
            setattr(order_items_edited_record, key, value)

        db.commit()

        db.refresh(order_items_edited_record)

        order_items_edited_record = (
            order_items_edited_record.to_dict()
            if hasattr(order_items_edited_record, "to_dict")
            else vars(order_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_edited_record": order_items_edited_record},
    }
    return res


async def delete_order_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OrderItems)
    query = query.filter(and_(models.OrderItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        order_items_deleted = record_to_delete.to_dict()
    else:
        order_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_deleted": order_items_deleted},
    }
    return res


async def get_order_discounts(
    request: Request,
    db: Session,
):

    query = db.query(models.OrderDiscounts)

    order_discounts_all = query.all()
    order_discounts_all = (
        [new_data.to_dict() for new_data in order_discounts_all]
        if order_discounts_all
        else order_discounts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_discounts_all": order_discounts_all},
    }
    return res


async def get_order_discounts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OrderDiscounts)
    query = query.filter(and_(models.OrderDiscounts.id == id))

    order_discounts_one = query.first()

    order_discounts_one = (
        (
            order_discounts_one.to_dict()
            if hasattr(order_discounts_one, "to_dict")
            else vars(order_discounts_one)
        )
        if order_discounts_one
        else order_discounts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_discounts_one": order_discounts_one},
    }
    return res


async def post_order_discounts(
    request: Request,
    db: Session,
    raw_data: schemas.PostOrderDiscounts,
):
    order_id: Union[int, float] = raw_data.order_id
    discount_id: Union[int, float] = raw_data.discount_id
    applied_value: float = raw_data.applied_value
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "order_id": order_id,
        "discount_id": discount_id,
        "applied_value": applied_value,
        "created_at_dt": created_at_dt,
    }
    new_order_discounts = models.OrderDiscounts(**record_to_be_added)
    db.add(new_order_discounts)
    db.commit()
    db.refresh(new_order_discounts)
    order_discounts_inserted_record = new_order_discounts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_discounts_inserted_record": order_discounts_inserted_record},
    }
    return res


async def put_order_discounts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOrderDiscountsId,
):
    id: str = raw_data.id
    order_id: Union[int, float] = raw_data.order_id
    discount_id: Union[int, float] = raw_data.discount_id
    applied_value: float = raw_data.applied_value
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.OrderDiscounts)
    query = query.filter(and_(models.OrderDiscounts.id == id))
    order_discounts_edited_record = query.first()

    if order_discounts_edited_record:
        for key, value in {
            "id": id,
            "order_id": order_id,
            "discount_id": discount_id,
            "applied_value": applied_value,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(order_discounts_edited_record, key, value)

        db.commit()

        db.refresh(order_discounts_edited_record)

        order_discounts_edited_record = (
            order_discounts_edited_record.to_dict()
            if hasattr(order_discounts_edited_record, "to_dict")
            else vars(order_discounts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_discounts_edited_record": order_discounts_edited_record},
    }
    return res


async def delete_order_discounts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OrderDiscounts)
    query = query.filter(and_(models.OrderDiscounts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        order_discounts_deleted = record_to_delete.to_dict()
    else:
        order_discounts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_discounts_deleted": order_discounts_deleted},
    }
    return res


async def get_discounts(
    request: Request,
    db: Session,
):

    query = db.query(models.Discounts)

    discounts_all = query.all()
    discounts_all = (
        [new_data.to_dict() for new_data in discounts_all]
        if discounts_all
        else discounts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"discounts_all": discounts_all},
    }
    return res


async def get_discounts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Discounts)
    query = query.filter(and_(models.Discounts.id == id))

    discounts_one = query.first()

    discounts_one = (
        (
            discounts_one.to_dict()
            if hasattr(discounts_one, "to_dict")
            else vars(discounts_one)
        )
        if discounts_one
        else discounts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"discounts_one": discounts_one},
    }
    return res


async def post_discounts(
    request: Request,
    db: Session,
    raw_data: schemas.PostDiscounts,
):
    code: str = raw_data.code
    description: str = raw_data.description
    discount_type: str = raw_data.discount_type
    discount_value: float = raw_data.discount_value
    min_order_amount: float = raw_data.min_order_amount
    is_active: Union[int, float] = raw_data.is_active
    valid_from_dt: str = convert_to_datetime(raw_data.valid_from_dt)
    valid_until_dt: str = convert_to_datetime(raw_data.valid_until_dt)
    usage_limit: Union[int, float] = raw_data.usage_limit
    usage_count: Union[int, float] = raw_data.usage_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "code": code,
        "is_active": is_active,
        "description": description,
        "usage_count": usage_count,
        "usage_limit": usage_limit,
        "created_at_dt": created_at_dt,
        "discount_type": discount_type,
        "valid_from_dt": valid_from_dt,
        "discount_value": discount_value,
        "valid_until_dt": valid_until_dt,
        "min_order_amount": min_order_amount,
    }
    new_discounts = models.Discounts(**record_to_be_added)
    db.add(new_discounts)
    db.commit()
    db.refresh(new_discounts)
    discounts_inserted_record = new_discounts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"discounts_inserted_record": discounts_inserted_record},
    }
    return res


async def put_discounts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDiscountsId,
):
    id: str = raw_data.id
    code: str = raw_data.code
    description: str = raw_data.description
    discount_type: str = raw_data.discount_type
    discount_value: float = raw_data.discount_value
    min_order_amount: float = raw_data.min_order_amount
    is_active: Union[int, float] = raw_data.is_active
    valid_from_dt: str = convert_to_datetime(raw_data.valid_from_dt)
    valid_until_dt: str = convert_to_datetime(raw_data.valid_until_dt)
    usage_limit: Union[int, float] = raw_data.usage_limit
    usage_count: Union[int, float] = raw_data.usage_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Discounts)
    query = query.filter(and_(models.Discounts.id == id))
    discounts_edited_record = query.first()

    if discounts_edited_record:
        for key, value in {
            "id": id,
            "code": code,
            "is_active": is_active,
            "description": description,
            "usage_count": usage_count,
            "usage_limit": usage_limit,
            "created_at_dt": created_at_dt,
            "discount_type": discount_type,
            "valid_from_dt": valid_from_dt,
            "discount_value": discount_value,
            "valid_until_dt": valid_until_dt,
            "min_order_amount": min_order_amount,
        }.items():
            setattr(discounts_edited_record, key, value)

        db.commit()

        db.refresh(discounts_edited_record)

        discounts_edited_record = (
            discounts_edited_record.to_dict()
            if hasattr(discounts_edited_record, "to_dict")
            else vars(discounts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"discounts_edited_record": discounts_edited_record},
    }
    return res


async def get_orders(
    request: Request,
    db: Session,
):

    query = db.query(models.Orders)

    orders_all = query.all()
    orders_all = (
        [new_data.to_dict() for new_data in orders_all] if orders_all else orders_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_all": orders_all},
    }
    return res


async def put_payment_methods_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPaymentMethodsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    is_active: Union[int, float] = raw_data.is_active
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PaymentMethods)
    query = query.filter(and_(models.PaymentMethods.id == id))
    payment_methods_edited_record = query.first()

    if payment_methods_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "is_active": is_active,
            "created_at_dt": created_at_dt,
            "display_order": display_order,
        }.items():
            setattr(payment_methods_edited_record, key, value)

        db.commit()

        db.refresh(payment_methods_edited_record)

        payment_methods_edited_record = (
            payment_methods_edited_record.to_dict()
            if hasattr(payment_methods_edited_record, "to_dict")
            else vars(payment_methods_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payment_methods_edited_record": payment_methods_edited_record},
    }
    return res


async def delete_payment_methods_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PaymentMethods)
    query = query.filter(and_(models.PaymentMethods.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        payment_methods_deleted = record_to_delete.to_dict()
    else:
        payment_methods_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payment_methods_deleted": payment_methods_deleted},
    }
    return res


async def delete_discounts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Discounts)
    query = query.filter(and_(models.Discounts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        discounts_deleted = record_to_delete.to_dict()
    else:
        discounts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"discounts_deleted": discounts_deleted},
    }
    return res


async def delete_staff_shifts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StaffShifts)
    query = query.filter(and_(models.StaffShifts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        staff_shifts_deleted = record_to_delete.to_dict()
    else:
        staff_shifts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"staff_shifts_deleted": staff_shifts_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def get_business_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BusinessSettings)
    query = query.filter(and_(models.BusinessSettings.id == id))

    business_settings_one = query.first()

    business_settings_one = (
        (
            business_settings_one.to_dict()
            if hasattr(business_settings_one, "to_dict")
            else vars(business_settings_one)
        )
        if business_settings_one
        else business_settings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"business_settings_one": business_settings_one},
    }
    return res


async def post_business_settings(
    request: Request,
    db: Session,
    raw_data: schemas.PostBusinessSettings,
):
    setting_key: str = raw_data.setting_key
    setting_value: str = raw_data.setting_value
    setting_group: str = raw_data.setting_group
    description: str = raw_data.description
    updated_by: Union[int, float] = raw_data.updated_by
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "updated_by": updated_by,
        "description": description,
        "setting_key": setting_key,
        "setting_group": setting_group,
        "setting_value": setting_value,
        "updated_at_dt": updated_at_dt,
    }
    new_business_settings = models.BusinessSettings(**record_to_be_added)
    db.add(new_business_settings)
    db.commit()
    db.refresh(new_business_settings)
    business_settings_inserted_record = new_business_settings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "business_settings_inserted_record": business_settings_inserted_record
        },
    }
    return res


async def get_customers(
    request: Request,
    db: Session,
):

    query = db.query(models.Customers)

    customers_all = query.all()
    customers_all = (
        [new_data.to_dict() for new_data in customers_all]
        if customers_all
        else customers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_all": customers_all},
    }
    return res


async def get_customers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Customers)
    query = query.filter(and_(models.Customers.id == id))

    customers_one = query.first()

    customers_one = (
        (
            customers_one.to_dict()
            if hasattr(customers_one, "to_dict")
            else vars(customers_one)
        )
        if customers_one
        else customers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_one": customers_one},
    }
    return res


async def post_customers(
    request: Request,
    db: Session,
    raw_data: schemas.PostCustomers,
):
    name: str = raw_data.name
    email: str = raw_data.email
    phone: str = raw_data.phone
    total_spend: float = raw_data.total_spend
    visit_count: Union[int, float] = raw_data.visit_count
    loyalty_points: Union[int, float] = raw_data.loyalty_points
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "email": email,
        "notes": notes,
        "phone": phone,
        "total_spend": total_spend,
        "visit_count": visit_count,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "loyalty_points": loyalty_points,
    }
    new_customers = models.Customers(**record_to_be_added)
    db.add(new_customers)
    db.commit()
    db.refresh(new_customers)
    customers_inserted_record = new_customers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_inserted_record": customers_inserted_record},
    }
    return res


async def put_customers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCustomersId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    email: str = raw_data.email
    phone: str = raw_data.phone
    total_spend: float = raw_data.total_spend
    visit_count: Union[int, float] = raw_data.visit_count
    loyalty_points: Union[int, float] = raw_data.loyalty_points
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Customers)
    query = query.filter(and_(models.Customers.id == id))
    customers_edited_record = query.first()

    if customers_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "email": email,
            "notes": notes,
            "phone": phone,
            "total_spend": total_spend,
            "visit_count": visit_count,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "loyalty_points": loyalty_points,
        }.items():
            setattr(customers_edited_record, key, value)

        db.commit()

        db.refresh(customers_edited_record)

        customers_edited_record = (
            customers_edited_record.to_dict()
            if hasattr(customers_edited_record, "to_dict")
            else vars(customers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_edited_record": customers_edited_record},
    }
    return res


async def delete_customers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Customers)
    query = query.filter(and_(models.Customers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        customers_deleted = record_to_delete.to_dict()
    else:
        customers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_deleted": customers_deleted},
    }
    return res


async def get_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Orders)
    query = query.filter(and_(models.Orders.id == id))

    orders_one = query.first()

    orders_one = (
        (orders_one.to_dict() if hasattr(orders_one, "to_dict") else vars(orders_one))
        if orders_one
        else orders_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_one": orders_one},
    }
    return res


async def post_orders(
    request: Request,
    db: Session,
    raw_data: schemas.PostOrders,
):
    cashier_id: Union[int, float] = raw_data.cashier_id
    customer_id: Union[int, float] = raw_data.customer_id
    subtotal: float = raw_data.subtotal
    discount_amount: float = raw_data.discount_amount
    tax_amount: float = raw_data.tax_amount
    total: float = raw_data.total
    payment_method: str = raw_data.payment_method
    status: str = raw_data.status
    notes: str = raw_data.notes
    receipt_number: str = raw_data.receipt_number
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "notes": notes,
        "total": total,
        "status": status,
        "subtotal": subtotal,
        "cashier_id": cashier_id,
        "tax_amount": tax_amount,
        "customer_id": customer_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "payment_method": payment_method,
        "receipt_number": receipt_number,
        "discount_amount": discount_amount,
    }
    new_orders = models.Orders(**record_to_be_added)
    db.add(new_orders)
    db.commit()
    db.refresh(new_orders)
    orders_inserted_record = new_orders.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_inserted_record": orders_inserted_record},
    }
    return res


async def put_orders_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOrdersId,
):
    id: str = raw_data.id
    cashier_id: Union[int, float] = raw_data.cashier_id
    customer_id: Union[int, float] = raw_data.customer_id
    subtotal: float = raw_data.subtotal
    discount_amount: float = raw_data.discount_amount
    tax_amount: float = raw_data.tax_amount
    total: float = raw_data.total
    payment_method: str = raw_data.payment_method
    status: str = raw_data.status
    notes: str = raw_data.notes
    receipt_number: str = raw_data.receipt_number
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Orders)
    query = query.filter(and_(models.Orders.id == id))
    orders_edited_record = query.first()

    if orders_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "total": total,
            "status": status,
            "subtotal": subtotal,
            "cashier_id": cashier_id,
            "tax_amount": tax_amount,
            "customer_id": customer_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "payment_method": payment_method,
            "receipt_number": receipt_number,
            "discount_amount": discount_amount,
        }.items():
            setattr(orders_edited_record, key, value)

        db.commit()

        db.refresh(orders_edited_record)

        orders_edited_record = (
            orders_edited_record.to_dict()
            if hasattr(orders_edited_record, "to_dict")
            else vars(orders_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_edited_record": orders_edited_record},
    }
    return res


async def delete_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Orders)
    query = query.filter(and_(models.Orders.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        orders_deleted = record_to_delete.to_dict()
    else:
        orders_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_deleted": orders_deleted},
    }
    return res


async def delete_stock_adjustments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StockAdjustments)
    query = query.filter(and_(models.StockAdjustments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        stock_adjustments_deleted = record_to_delete.to_dict()
    else:
        stock_adjustments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_adjustments_deleted": stock_adjustments_deleted},
    }
    return res


async def put_business_settings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBusinessSettingsId,
):
    id: str = raw_data.id
    setting_key: str = raw_data.setting_key
    setting_value: str = raw_data.setting_value
    setting_group: str = raw_data.setting_group
    description: str = raw_data.description
    updated_by: Union[int, float] = raw_data.updated_by
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.BusinessSettings)
    query = query.filter(and_(models.BusinessSettings.id == id))
    business_settings_edited_record = query.first()

    if business_settings_edited_record:
        for key, value in {
            "id": id,
            "updated_by": updated_by,
            "description": description,
            "setting_key": setting_key,
            "setting_group": setting_group,
            "setting_value": setting_value,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(business_settings_edited_record, key, value)

        db.commit()

        db.refresh(business_settings_edited_record)

        business_settings_edited_record = (
            business_settings_edited_record.to_dict()
            if hasattr(business_settings_edited_record, "to_dict")
            else vars(business_settings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"business_settings_edited_record": business_settings_edited_record},
    }
    return res


async def delete_business_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BusinessSettings)
    query = query.filter(and_(models.BusinessSettings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        business_settings_deleted = record_to_delete.to_dict()
    else:
        business_settings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"business_settings_deleted": business_settings_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """EjL-fMHRCi3bFp_WKIwu3y3Q3P6HAs0IP3UgfbgWMzE=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def get_stock_adjustments(
    request: Request,
    db: Session,
):

    query = db.query(models.StockAdjustments)

    stock_adjustments_all = query.all()
    stock_adjustments_all = (
        [new_data.to_dict() for new_data in stock_adjustments_all]
        if stock_adjustments_all
        else stock_adjustments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_adjustments_all": stock_adjustments_all},
    }
    return res


async def get_stock_adjustments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StockAdjustments)
    query = query.filter(and_(models.StockAdjustments.id == id))

    stock_adjustments_one = query.first()

    stock_adjustments_one = (
        (
            stock_adjustments_one.to_dict()
            if hasattr(stock_adjustments_one, "to_dict")
            else vars(stock_adjustments_one)
        )
        if stock_adjustments_one
        else stock_adjustments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_adjustments_one": stock_adjustments_one},
    }
    return res


async def post_stock_adjustments(
    request: Request,
    db: Session,
    raw_data: schemas.PostStockAdjustments,
):
    product_id: Union[int, float] = raw_data.product_id
    adjusted_by: Union[int, float] = raw_data.adjusted_by
    quantity_before: Union[int, float] = raw_data.quantity_before
    quantity_after: Union[int, float] = raw_data.quantity_after
    adjustment_delta: Union[int, float] = raw_data.adjustment_delta
    reason: str = raw_data.reason
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "reason": reason,
        "product_id": product_id,
        "adjusted_by": adjusted_by,
        "created_at_dt": created_at_dt,
        "quantity_after": quantity_after,
        "quantity_before": quantity_before,
        "adjustment_delta": adjustment_delta,
    }
    new_stock_adjustments = models.StockAdjustments(**record_to_be_added)
    db.add(new_stock_adjustments)
    db.commit()
    db.refresh(new_stock_adjustments)
    stock_adjustments_inserted_record = new_stock_adjustments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "stock_adjustments_inserted_record": stock_adjustments_inserted_record
        },
    }
    return res


async def put_stock_adjustments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStockAdjustmentsId,
):
    id: str = raw_data.id
    product_id: Union[int, float] = raw_data.product_id
    adjusted_by: Union[int, float] = raw_data.adjusted_by
    quantity_before: Union[int, float] = raw_data.quantity_before
    quantity_after: Union[int, float] = raw_data.quantity_after
    adjustment_delta: Union[int, float] = raw_data.adjustment_delta
    reason: str = raw_data.reason
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StockAdjustments)
    query = query.filter(and_(models.StockAdjustments.id == id))
    stock_adjustments_edited_record = query.first()

    if stock_adjustments_edited_record:
        for key, value in {
            "id": id,
            "reason": reason,
            "product_id": product_id,
            "adjusted_by": adjusted_by,
            "created_at_dt": created_at_dt,
            "quantity_after": quantity_after,
            "quantity_before": quantity_before,
            "adjustment_delta": adjustment_delta,
        }.items():
            setattr(stock_adjustments_edited_record, key, value)

        db.commit()

        db.refresh(stock_adjustments_edited_record)

        stock_adjustments_edited_record = (
            stock_adjustments_edited_record.to_dict()
            if hasattr(stock_adjustments_edited_record, "to_dict")
            else vars(stock_adjustments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_adjustments_edited_record": stock_adjustments_edited_record},
    }
    return res


async def get_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))

    categories_one = query.first()

    categories_one = (
        (
            categories_one.to_dict()
            if hasattr(categories_one, "to_dict")
            else vars(categories_one)
        )
        if categories_one
        else categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_one": categories_one},
    }
    return res


async def post_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostCategories,
):
    name: str = raw_data.name
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "description": description,
        "created_at_dt": created_at_dt,
    }
    new_categories = models.Categories(**record_to_be_added)
    db.add(new_categories)
    db.commit()
    db.refresh(new_categories)
    categories_inserted_record = new_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_inserted_record": categories_inserted_record},
    }
    return res


async def put_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCategoriesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))
    categories_edited_record = query.first()

    if categories_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "description": description,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(categories_edited_record, key, value)

        db.commit()

        db.refresh(categories_edited_record)

        categories_edited_record = (
            categories_edited_record.to_dict()
            if hasattr(categories_edited_record, "to_dict")
            else vars(categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_edited_record": categories_edited_record},
    }
    return res


async def delete_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        categories_deleted = record_to_delete.to_dict()
    else:
        categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_deleted": categories_deleted},
    }
    return res
