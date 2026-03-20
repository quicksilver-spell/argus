from pydantic import BaseModel
from typing import Optional


class AppCreate(BaseModel):
    name: str
    play_id: Optional[str] = None
    store_id: Optional[str] = None
    meta_page_id: Optional[str] = None


class AppUpdate(BaseModel):
    name: Optional[str] = None
    play_id: Optional[str] = None
    store_id: Optional[str] = None
    meta_page_id: Optional[str] = None
    is_active: Optional[bool] = None


class AppResponse(BaseModel):
    id: int
    name: str
    play_id: Optional[str]
    store_id: Optional[str]
    meta_page_id: Optional[str]
    is_active: bool
    created_at: str


class SnapshotData(BaseModel):
    app_id: int
    source: str
    version: Optional[str] = None
    rating: Optional[float] = None
    review_count: Optional[int] = None
    whats_new: Optional[str] = None
    icon_path: Optional[str] = None
    screenshots_json: Optional[str] = None
    raw_json: str


class ChangeEvent(BaseModel):
    id: int
    app_id: int
    snapshot_id: int
    detected_at: str
    field: str
    old_value: Optional[str]
    new_value: Optional[str]
    slack_sent: bool


class AdCreative(BaseModel):
    id: int
    app_id: int
    collected_at: str
    ad_id: str
    ad_type: Optional[str]
    title: Optional[str]
    body: Optional[str]
    local_path: Optional[str]


class CollectionRun(BaseModel):
    id: int
    started_at: str
    finished_at: Optional[str]
    triggered_by: str
    status: str
    error_message: Optional[str]
    apps_processed: int
