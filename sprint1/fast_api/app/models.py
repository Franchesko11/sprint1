from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum

class StatusEnum(str, Enum):
    new = "new"
    pending = "pending"
    accepted = "accepted"
    rejected = "rejected"

class UserBase(BaseModel):
    email: EmailStr
    fam: str
    name: str
    otc: Optional[str] = None
    phone: str

class Coords(BaseModel):
    latitude: float
    longitude: float
    height: int

class Level(BaseModel):
    winter: Optional[str] = None
    summer: Optional[str] = None
    autumn: Optional[str] = None
    spring: Optional[str] = None

class Image(BaseModel):
    data: str  # base64 encoded image
    title: str

class PerevalAdded(BaseModel):
    user: UserBase
    coords: Coords
    level: Level
    images: List[Image]
    beauty_title: str = Field(..., alias="beautyTitle")
    title: str
    other_titles: Optional[str] = None
    connect: Optional[str] = None

class PerevalResponse(BaseModel):
    status: int
    message: str
    id: Optional[int] = None