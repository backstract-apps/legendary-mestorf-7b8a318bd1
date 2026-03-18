from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException, status
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import random
import asyncio
from pathlib import Path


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


async def get_emp1(request: Request, db: Session):

    query = db.query(models.Emp1)

    emp1_all = query.all()
    emp1_all = [new_data.to_dict() for new_data in emp1_all] if emp1_all else emp1_all

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"emp1_all": emp1_all},
    }
    return res


async def get_emp1_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Emp1)
    query = query.filter(and_(models.Emp1.id == id))

    emp1_one = query.first()

    emp1_one = (
        (emp1_one.to_dict() if hasattr(emp1_one, "to_dict") else vars(emp1_one))
        if emp1_one
        else emp1_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"emp1_one": emp1_one},
    }
    return res


async def put_emp1_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEmp1Id,
):
    id: Union[int, float] = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Emp1)
    query = query.filter(and_(models.Emp1.id == id))
    emp1_edited_record = query.first()

    if emp1_edited_record:
        for key, value in {"id": id, "email": email, "password": password}.items():
            setattr(emp1_edited_record, key, value)

        db.commit()

        db.refresh(emp1_edited_record)

        emp1_edited_record = (
            emp1_edited_record.to_dict()
            if hasattr(emp1_edited_record, "to_dict")
            else vars(emp1_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"emp1_edited_record": emp1_edited_record},
    }
    return res


async def delete_emp1_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Emp1)
    query = query.filter(and_(models.Emp1.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        emp1_deleted = record_to_delete.to_dict()
    else:
        emp1_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"emp1_deleted": emp1_deleted},
    }
    return res


async def post_emp1(
    request: Request,
    db: Session,
    raw_data: schemas.PostEmp1,
):
    id: Union[int, float] = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password

    record_to_be_added = {"id": id, "email": email, "password": password}
    new_emp1 = models.Emp1(**record_to_be_added)
    db.add(new_emp1)
    db.commit()
    db.refresh(new_emp1)
    emp1_inserted_record = new_emp1.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"emp1_inserted_record": emp1_inserted_record},
    }
    return res
