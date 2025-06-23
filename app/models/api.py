"""
API models for request/response validation
"""

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class UserBase(BaseModel):
    """Base user model"""

    username: str = Field(..., description="GitHub username")
    email: Optional[str] = Field(None, description="Email address")
    avatar_url: Optional[str] = Field(None, description="Avatar URL")


class UserCreate(UserBase):
    """User creation model"""

    github_id: int = Field(..., description="GitHub user ID")
    access_token: Optional[str] = None
    refresh_token: Optional[str] = None


class UserResponse(UserBase):
    """User response model"""

    id: str = Field(..., description="User ID")
    github_id: int = Field(..., description="GitHub user ID")
    is_active: bool = Field(True, description="User is active")
    is_admin: bool = Field(False, description="User is admin")
    created_at: datetime = Field(..., description="Creation timestamp")
    modified_at: datetime = Field(..., description="Last modification timestamp")

    class Config:
        from_attributes = True


class LoginResponse(BaseModel):
    """Login response model"""

    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field("bearer", description="Token type")
    user: UserResponse = Field(..., description="User information")


class ReleaseBase(BaseModel):
    """Base release model"""

    version_number: str = Field(..., description="Version number")
    name: Optional[str] = Field(None, description="Release name")
    description: Optional[str] = Field(None, description="Release description")
    release_date: Optional[datetime] = Field(None, description="Release date")


class ReleaseCreate(ReleaseBase):
    """Release creation model"""

    source_url: Optional[str] = Field(None, description="Source URL")
    raw_response: Optional[Dict[str, Any]] = Field(None, description="Raw API response")


class ReleaseResponse(ReleaseBase):
    """Release response model"""

    id: str = Field(..., description="Release ID")
    is_published: bool = Field(False, description="Release is published")
    created_at: datetime = Field(..., description="Creation timestamp")
    modified_at: datetime = Field(..., description="Last modification timestamp")

    class Config:
        from_attributes = True


class EntryBase(BaseModel):
    """Base entry model"""

    category: Optional[str] = Field(None, description="Entry category")
    raw_content: Optional[str] = Field(None, description="Original raw content")
    inferred_content: Optional[str] = Field(None, description="AI-inferred content")
    final_content: Optional[str] = Field(None, description="Final published content")


class EntryCreate(EntryBase):
    """Entry creation model"""

    release_id: str = Field(..., description="Associated release ID")
    source_url: Optional[str] = Field(None, description="Source URL")
    raw_response: Optional[Dict[str, Any]] = Field(None, description="Raw API response")


class EntryResponse(EntryBase):
    """Entry response model"""

    id: str = Field(..., description="Entry ID")
    release_id: str = Field(..., description="Associated release ID")
    inferred_category: Optional[str] = Field(None, description="AI-inferred category")
    entry_quality: int = Field(0, description="Entry quality score (0-100)")
    transformation_quality: int = Field(
        0, description="Transformation quality score (0-100)"
    )
    related_entries: List[str] = Field(
        default_factory=list, description="Related entry IDs"
    )
    created_at: datetime = Field(..., description="Creation timestamp")
    modified_at: datetime = Field(..., description="Last modification timestamp")

    class Config:
        from_attributes = True


class ErrorResponse(BaseModel):
    """Error response model"""

    detail: str = Field(..., description="Error detail message")
    code: Optional[str] = Field(None, description="Error code")


class MessageResponse(BaseModel):
    """Generic message response"""

    message: str = Field(..., description="Response message")


class PaginatedResponse(BaseModel):
    """Paginated response model"""

    items: List[Any] = Field(..., description="List of items")
    total: int = Field(..., description="Total number of items")
    page: int = Field(..., description="Current page number")
    per_page: int = Field(..., description="Items per page")
    pages: int = Field(..., description="Total number of pages")

    @classmethod
    def create(cls, items: List[Any], total: int, page: int, per_page: int):
        """Create paginated response"""
        pages = (total + per_page - 1) // per_page
        return cls(items=items, total=total, page=page, per_page=per_page, pages=pages)
