import pytest

from plantguide.care.filtering import filter_species_by_care
from plantguide.data.loader import load_species_catalog


def test_filter_species_by_light_and_water_uses_intersection() -> None:
    species = [
        {"id": "sun", "care": {"light": "Full sun", "water": "Water weekly"}},
        {"id": "shade", "care": {"light": "Low light", "water": "Water weekly"}},
        {"id": "dry", "care": {"light": "Full sun", "water": "Let soil dry"}},
    ]

    matches = filter_species_by_care(species, light="sun", water="weekly")

    assert [item["id"] for item in matches] == ["sun"]


def test_filter_species_by_care_matches_catalog_and_requires_a_filter() -> None:
    matches = filter_species_by_care(load_species_catalog(), light="bright")

    assert matches
    assert all("bright" in str(item["care"].get("light") or "").lower() for item in matches)
    with pytest.raises(ValueError, match="provide --light"):
        filter_species_by_care(load_species_catalog())

def test_species_toxicity_field_normalized() -> None:
    from plantguide.data.loader import list_species_files, load_species
    for path in list_species_files():
        sp = load_species(path)
        tox = sp.get("toxicity")
        assert isinstance(tox, list), f"{path.name}: toxicity should be list, got {type(tox).__name__}"
        for item in tox:
            assert isinstance(item, str)


def test_species_list_pet_safe_filter() -> None:
    from pathlib import Path
    from plantguide.data.loader import list_species_files, load_species
    safe = []
    for path in list_species_files():
        sp = load_species(path)
        if "pet_safe" in (sp.get("toxicity") or []):
            safe.append(sp)
    assert len(safe) >= 40, f"Expected at least 40 pet-safe species, got {len(safe)}"


def test_species_list_toxic_filter() -> None:
    from plantguide.data.loader import list_species_files, load_species
    toxic = []
    for path in list_species_files():
        sp = load_species(path)
        if "toxic_to_pets" in (sp.get("toxicity") or []):
            toxic.append(sp)
    assert len(toxic) >= 5, f"Expected at least 5 toxic species, got {len(toxic)}"
