"""Request and response models for the StructLab API."""

from __future__ import annotations

from pydantic import BaseModel, Field


class KeyValueRequest(BaseModel):
    key: str = Field(..., min_length=1, max_length=64)
    value: str = Field(..., min_length=1, max_length=128)


class KeyRequest(BaseModel):
    key: str = Field(..., min_length=1, max_length=64)


class IntKeyRequest(BaseModel):
    key: int


class IntValueRequest(BaseModel):
    value: int


class IntListRequest(BaseModel):
    values: list[int] = Field(..., min_length=1, max_length=64)


class PathRequest(BaseModel):
    start: str = Field(..., min_length=1, max_length=32)
    goal: str = Field(..., min_length=1, max_length=32)


class LRUConfigRequest(BaseModel):
    capacity: int = Field(4, ge=1, le=16)


class BenchmarkRequest(BaseModel):
    sizes: list[int] | None = Field(
        default=None,
        description="Optional input sizes. Defaults to 100 through 10,000.",
    )
    seed: int = 42
