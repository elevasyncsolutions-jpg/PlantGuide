from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field, field_validator


class SpeciesCare(BaseModel):
    summary: str = ""
    light: str = ""
    water: str = ""
    soil: str = ""
    humidity: str = ""
    temperature_c: str = ""
    fertilizer: str = ""
    toxicity: str = ""
    common_issues: list[str] = Field(default_factory=list)
    tips: list[str] = Field(default_factory=list)


class Species(BaseModel):
    id: str
    common_name: str = ""
    scientific_name: str = ""
    tags: list[str] = Field(default_factory=list)
    care: SpeciesCare = Field(default_factory=SpeciesCare)
    toxicity: list[str] | str = Field(default_factory=list)

    @field_validator("id")
    @classmethod
    def id_must_be_valid(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("species id must not be empty")
        if not v.replace("_", "").replace("-", "").isalnum():
            raise ValueError("species id must contain only alphanumeric chars, underscores, and hyphens")
        return v.strip().lower()

    @field_validator("toxicity")
    @classmethod
    def normalize_toxicity(cls, v: list[str] | str) -> list[str]:
        if isinstance(v, str):
            return [v]
        return v


class Sample(BaseModel):
    id: str = ""
    tags: list[str] = Field(default_factory=list)
    expected_species: str | None = None
    language: str = ""
    frames: int = 0

    @field_validator("expected_species")
    @classmethod
    def validate_expected(cls, v: str | None) -> str | None:
        if v is not None and not v.strip():
            return None
        return v


def validate_species_dict(data: dict) -> list[str]:
    errors: list[str] = []
    try:
        Species(**data)
    except Exception as e:
        errors.append(str(e))
    if not data.get("care", {}).get("summary"):
        errors.append("care.summary: missing required field")
    if not data.get("care", {}).get("light"):
        errors.append("care.light: missing required field")
    if not data.get("care", {}).get("water"):
        errors.append("care.water: missing required field")
    return errors


def validate_species_file(path: str | Path) -> list[str]:
    import json
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return validate_species_dict(data)


def validate_sample_dict(data: dict) -> list[str]:
    errors: list[str] = []
    try:
        Sample(**data)
    except Exception as e:
        errors.append(str(e))
    return errors


def validate_catalog() -> dict:
    from plantguide.data.loader import list_species_files
    total = 0
    valid = 0
    all_errors: dict[str, list[str]] = {}
    for path in list_species_files():
        total += 1
        errs = validate_species_file(path)
        if errs:
            all_errors[path.name] = errs
        else:
            valid += 1
    return {
        "total": total,
        "valid": valid,
        "invalid": total - valid,
        "errors": all_errors,
    }

