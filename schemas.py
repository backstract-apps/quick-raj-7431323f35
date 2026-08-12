from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class LearningRoadmaps(BaseModel):
    user_id: int
    goal: str
    skill_level: str
    known_skills: Optional[str]=None
    daily_hours: Optional[float]=None
    target_weeks: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadLearningRoadmaps(BaseModel):
    user_id: int
    goal: str
    skill_level: str
    known_skills: Optional[str]=None
    daily_hours: Optional[float]=None
    target_weeks: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class QuizAttempts(BaseModel):
    user_id: int
    topic_id: int
    questions_snapshot: Optional[str]=None
    answers: Optional[str]=None
    score: Optional[Union[int, float]]=None
    passed: Optional[Union[int, float]]=None
    attempted_at_dt: Optional[Any]=None


class ReadQuizAttempts(BaseModel):
    user_id: int
    topic_id: int
    questions_snapshot: Optional[str]=None
    answers: Optional[str]=None
    score: Optional[Union[int, float]]=None
    passed: Optional[Union[int, float]]=None
    attempted_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class RoadmapTopics(BaseModel):
    roadmap_id: int
    title: str
    description: Optional[str]=None
    order_index: int
    estimated_hours: Optional[float]=None
    resources: Optional[str]=None
    status: Optional[str]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadRoadmapTopics(BaseModel):
    roadmap_id: int
    title: str
    description: Optional[str]=None
    order_index: int
    estimated_hours: Optional[float]=None
    resources: Optional[str]=None
    status: Optional[str]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    display_name: Optional[str]=None
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    display_name: Optional[str]=None
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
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




class PostUserProfiles(BaseModel):
    user_id: int = Field(...)
    display_name: Optional[str]=None
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    display_name: Optional[str]=None
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostQuizAttempts(BaseModel):
    user_id: int = Field(...)
    topic_id: int = Field(...)
    questions_snapshot: Optional[str]=None
    answers: Optional[str]=None
    score: Optional[int]=None
    passed: Optional[int]=None
    attempted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutQuizAttemptsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    topic_id: int = Field(...)
    questions_snapshot: Optional[str]=None
    answers: Optional[str]=None
    score: Optional[int]=None
    passed: Optional[int]=None
    attempted_at_dt: Optional[str]=None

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



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostRoadmapTopics(BaseModel):
    roadmap_id: int = Field(...)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    order_index: int = Field(...)
    estimated_hours: Optional[Any]=None
    resources: Optional[str]=None
    status: Optional[str]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRoadmapTopicsId(BaseModel):
    id: str = Field(..., max_length=100)
    roadmap_id: int = Field(...)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    order_index: int = Field(...)
    estimated_hours: Optional[Any]=None
    resources: Optional[str]=None
    status: Optional[str]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLearningRoadmaps(BaseModel):
    user_id: int = Field(...)
    goal: str = Field(..., max_length=255)
    skill_level: str = Field(..., max_length=50)
    known_skills: Optional[str]=None
    daily_hours: Optional[Any]=None
    target_weeks: Optional[int]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLearningRoadmapsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    goal: str = Field(..., max_length=255)
    skill_level: str = Field(..., max_length=50)
    known_skills: Optional[str]=None
    daily_hours: Optional[Any]=None
    target_weeks: Optional[int]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetQuizAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for get_quiz_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteQuizAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for delete_quiz_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRoadmapTopicsIdQueryParams(BaseModel):
    """Query parameter validation for get_roadmap_topics_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRoadmapTopicsIdQueryParams(BaseModel):
    """Query parameter validation for delete_roadmap_topics_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLearningRoadmapsIdQueryParams(BaseModel):
    """Query parameter validation for get_learning_roadmaps_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLearningRoadmapsIdQueryParams(BaseModel):
    """Query parameter validation for delete_learning_roadmaps_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
