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
    if isinstance(date_string, datetime):
        return date_string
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJtZGxhd2hlbWFoZnV6eDdAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiNzEwOWI2NzMzMmFlNDg5Y2JiYjViMTU3MDFkNWUzODMiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjExNCIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiTUQgTGF3aGUgTWFoZnV6TGlraG9uIiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzg3MTY5MDQ1LCAiZXhwaXJ5X3RpbWUiOiAxNzg3MTY5MDQ1fXUSKc-gNpuidIuQ-u5Le_DTAYJroVdkp-laMKuw4RsDzahOyxU4gDAm5luSGq0B-yCfYXI3tQoFYpLDDICRqwU",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_d569f42cc3924590b743ad8da896e7f2",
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

    secret_key = """J0MwzzHEKRl98rS0-a1VNCwDF_ztRL7Eyy0f6GVz0lk="""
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


async def get_roadmap_topics(
    request: Request,
    db: Session,
):

    query = db.query(models.RoadmapTopics)

    roadmap_topics_all = query.all()
    roadmap_topics_all = (
        [new_data.to_dict() for new_data in roadmap_topics_all]
        if roadmap_topics_all
        else roadmap_topics_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"roadmap_topics_all": roadmap_topics_all},
    }
    return res


async def get_learning_roadmaps(
    request: Request,
    db: Session,
):

    query = db.query(models.LearningRoadmaps)

    learning_roadmaps_all = query.all()
    learning_roadmaps_all = (
        [new_data.to_dict() for new_data in learning_roadmaps_all]
        if learning_roadmaps_all
        else learning_roadmaps_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"learning_roadmaps_all": learning_roadmaps_all},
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


async def get_quiz_attempts(
    request: Request,
    db: Session,
):

    query = db.query(models.QuizAttempts)

    quiz_attempts_all = query.all()
    quiz_attempts_all = (
        [new_data.to_dict() for new_data in quiz_attempts_all]
        if quiz_attempts_all
        else quiz_attempts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_attempts_all": quiz_attempts_all},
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
    display_name: str = raw_data.display_name
    bio: str = raw_data.bio
    avatar_url: str = raw_data.avatar_url
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "bio": bio,
        "user_id": user_id,
        "avatar_url": avatar_url,
        "display_name": display_name,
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
    display_name: str = raw_data.display_name
    bio: str = raw_data.bio
    avatar_url: str = raw_data.avatar_url
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "user_id": user_id,
            "avatar_url": avatar_url,
            "display_name": display_name,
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


async def get_quiz_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QuizAttempts)
    query = query.filter(and_(models.QuizAttempts.id == id))

    quiz_attempts_one = query.first()

    quiz_attempts_one = (
        (
            quiz_attempts_one.to_dict()
            if hasattr(quiz_attempts_one, "to_dict")
            else vars(quiz_attempts_one)
        )
        if quiz_attempts_one
        else quiz_attempts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_attempts_one": quiz_attempts_one},
    }
    return res


async def post_quiz_attempts(
    request: Request,
    db: Session,
    raw_data: schemas.PostQuizAttempts,
):
    user_id: Union[int, float] = raw_data.user_id
    topic_id: Union[int, float] = raw_data.topic_id
    questions_snapshot: str = raw_data.questions_snapshot
    answers: str = raw_data.answers
    score: Union[int, float] = raw_data.score
    passed: Union[int, float] = raw_data.passed
    attempted_at_dt: str = convert_to_datetime(raw_data.attempted_at_dt)

    record_to_be_added = {
        "score": score,
        "passed": passed,
        "answers": answers,
        "user_id": user_id,
        "topic_id": topic_id,
        "attempted_at_dt": attempted_at_dt,
        "questions_snapshot": questions_snapshot,
    }
    new_quiz_attempts = models.QuizAttempts(**record_to_be_added)
    db.add(new_quiz_attempts)
    db.commit()
    db.refresh(new_quiz_attempts)
    quiz_attempts_inserted_record = new_quiz_attempts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_attempts_inserted_record": quiz_attempts_inserted_record},
    }
    return res


async def put_quiz_attempts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutQuizAttemptsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    topic_id: Union[int, float] = raw_data.topic_id
    questions_snapshot: str = raw_data.questions_snapshot
    answers: str = raw_data.answers
    score: Union[int, float] = raw_data.score
    passed: Union[int, float] = raw_data.passed
    attempted_at_dt: str = convert_to_datetime(raw_data.attempted_at_dt)

    query = db.query(models.QuizAttempts)
    query = query.filter(and_(models.QuizAttempts.id == id))
    quiz_attempts_edited_record = query.first()

    if quiz_attempts_edited_record:
        for key, value in {
            "id": id,
            "score": score,
            "passed": passed,
            "answers": answers,
            "user_id": user_id,
            "topic_id": topic_id,
            "attempted_at_dt": attempted_at_dt,
            "questions_snapshot": questions_snapshot,
        }.items():
            setattr(quiz_attempts_edited_record, key, value)

        db.commit()

        db.refresh(quiz_attempts_edited_record)

        quiz_attempts_edited_record = (
            quiz_attempts_edited_record.to_dict()
            if hasattr(quiz_attempts_edited_record, "to_dict")
            else vars(quiz_attempts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_attempts_edited_record": quiz_attempts_edited_record},
    }
    return res


async def delete_quiz_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QuizAttempts)
    query = query.filter(and_(models.QuizAttempts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        quiz_attempts_deleted = record_to_delete.to_dict()
    else:
        quiz_attempts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_attempts_deleted": quiz_attempts_deleted},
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
            """J0MwzzHEKRl98rS0-a1VNCwDF_ztRL7Eyy0f6GVz0lk=""",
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


async def get_roadmap_topics_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RoadmapTopics)
    query = query.filter(and_(models.RoadmapTopics.id == id))

    roadmap_topics_one = query.first()

    roadmap_topics_one = (
        (
            roadmap_topics_one.to_dict()
            if hasattr(roadmap_topics_one, "to_dict")
            else vars(roadmap_topics_one)
        )
        if roadmap_topics_one
        else roadmap_topics_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"roadmap_topics_one": roadmap_topics_one},
    }
    return res


async def post_roadmap_topics(
    request: Request,
    db: Session,
    raw_data: schemas.PostRoadmapTopics,
):
    roadmap_id: Union[int, float] = raw_data.roadmap_id
    title: str = raw_data.title
    description: str = raw_data.description
    order_index: Union[int, float] = raw_data.order_index
    estimated_hours: float = raw_data.estimated_hours
    resources: str = raw_data.resources
    status: str = raw_data.status
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "status": status,
        "resources": resources,
        "roadmap_id": roadmap_id,
        "description": description,
        "order_index": order_index,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "completed_at_dt": completed_at_dt,
        "estimated_hours": estimated_hours,
    }
    new_roadmap_topics = models.RoadmapTopics(**record_to_be_added)
    db.add(new_roadmap_topics)
    db.commit()
    db.refresh(new_roadmap_topics)
    roadmap_topics_inserted_record = new_roadmap_topics.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"roadmap_topics_inserted_record": roadmap_topics_inserted_record},
    }
    return res


async def put_roadmap_topics_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRoadmapTopicsId,
):
    id: str = raw_data.id
    roadmap_id: Union[int, float] = raw_data.roadmap_id
    title: str = raw_data.title
    description: str = raw_data.description
    order_index: Union[int, float] = raw_data.order_index
    estimated_hours: float = raw_data.estimated_hours
    resources: str = raw_data.resources
    status: str = raw_data.status
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.RoadmapTopics)
    query = query.filter(and_(models.RoadmapTopics.id == id))
    roadmap_topics_edited_record = query.first()

    if roadmap_topics_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "status": status,
            "resources": resources,
            "roadmap_id": roadmap_id,
            "description": description,
            "order_index": order_index,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "completed_at_dt": completed_at_dt,
            "estimated_hours": estimated_hours,
        }.items():
            setattr(roadmap_topics_edited_record, key, value)

        db.commit()

        db.refresh(roadmap_topics_edited_record)

        roadmap_topics_edited_record = (
            roadmap_topics_edited_record.to_dict()
            if hasattr(roadmap_topics_edited_record, "to_dict")
            else vars(roadmap_topics_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"roadmap_topics_edited_record": roadmap_topics_edited_record},
    }
    return res


async def delete_roadmap_topics_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RoadmapTopics)
    query = query.filter(and_(models.RoadmapTopics.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        roadmap_topics_deleted = record_to_delete.to_dict()
    else:
        roadmap_topics_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"roadmap_topics_deleted": roadmap_topics_deleted},
    }
    return res


async def get_learning_roadmaps_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LearningRoadmaps)
    query = query.filter(and_(models.LearningRoadmaps.id == id))

    learning_roadmaps_one = query.first()

    learning_roadmaps_one = (
        (
            learning_roadmaps_one.to_dict()
            if hasattr(learning_roadmaps_one, "to_dict")
            else vars(learning_roadmaps_one)
        )
        if learning_roadmaps_one
        else learning_roadmaps_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"learning_roadmaps_one": learning_roadmaps_one},
    }
    return res


async def post_learning_roadmaps(
    request: Request,
    db: Session,
    raw_data: schemas.PostLearningRoadmaps,
):
    user_id: Union[int, float] = raw_data.user_id
    goal: str = raw_data.goal
    skill_level: str = raw_data.skill_level
    known_skills: str = raw_data.known_skills
    daily_hours: float = raw_data.daily_hours
    target_weeks: Union[int, float] = raw_data.target_weeks
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "goal": goal,
        "status": status,
        "user_id": user_id,
        "daily_hours": daily_hours,
        "skill_level": skill_level,
        "known_skills": known_skills,
        "target_weeks": target_weeks,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_learning_roadmaps = models.LearningRoadmaps(**record_to_be_added)
    db.add(new_learning_roadmaps)
    db.commit()
    db.refresh(new_learning_roadmaps)
    learning_roadmaps_inserted_record = new_learning_roadmaps.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "learning_roadmaps_inserted_record": learning_roadmaps_inserted_record
        },
    }
    return res


async def put_learning_roadmaps_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLearningRoadmapsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    goal: str = raw_data.goal
    skill_level: str = raw_data.skill_level
    known_skills: str = raw_data.known_skills
    daily_hours: float = raw_data.daily_hours
    target_weeks: Union[int, float] = raw_data.target_weeks
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.LearningRoadmaps)
    query = query.filter(and_(models.LearningRoadmaps.id == id))
    learning_roadmaps_edited_record = query.first()

    if learning_roadmaps_edited_record:
        for key, value in {
            "id": id,
            "goal": goal,
            "status": status,
            "user_id": user_id,
            "daily_hours": daily_hours,
            "skill_level": skill_level,
            "known_skills": known_skills,
            "target_weeks": target_weeks,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(learning_roadmaps_edited_record, key, value)

        db.commit()

        db.refresh(learning_roadmaps_edited_record)

        learning_roadmaps_edited_record = (
            learning_roadmaps_edited_record.to_dict()
            if hasattr(learning_roadmaps_edited_record, "to_dict")
            else vars(learning_roadmaps_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"learning_roadmaps_edited_record": learning_roadmaps_edited_record},
    }
    return res


async def delete_learning_roadmaps_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LearningRoadmaps)
    query = query.filter(and_(models.LearningRoadmaps.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        learning_roadmaps_deleted = record_to_delete.to_dict()
    else:
        learning_roadmaps_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"learning_roadmaps_deleted": learning_roadmaps_deleted},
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

    secret_key = """J0MwzzHEKRl98rS0-a1VNCwDF_ztRL7Eyy0f6GVz0lk="""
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
