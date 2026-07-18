from __future__ import annotations

from plantguide.models.schemas import (
    Sample,
    Species,
    SpeciesCare,
    validate_catalog,
    validate_sample_dict,
    validate_species_dict,
    validate_species_file,
)


def test_species_valid() -> None:
    sp = Species(id="test_plant", common_name="Test Plant")
    assert sp.id == "test_plant"


def test_species_toxicity_normalized() -> None:
    sp = Species(id="t", toxicity="Non-toxic")
    assert sp.toxicity == ["Non-toxic"]


def test_species_toxicity_list() -> None:
    sp = Species(id="t", toxicity=["toxic_to_pets"])
    assert sp.toxicity == ["toxic_to_pets"]


def test_species_id_lowercased() -> None:
    sp = Species(id="TEST_Plant")
    assert sp.id == "test_plant"


def test_validate_good_species() -> None:
    errors = validate_species_dict({
        "id": "good",
        "care": {"summary": "A plant", "light": "Bright", "water": "Moderate"},
    })
    assert len(errors) == 0


def test_validate_bad_species() -> None:
    errors = validate_species_dict({
        "id": "",
        "care": {},
    })
    assert len(errors) > 0


def test_sample_valid() -> None:
    s = Sample(id="test_sample", tags=["green"], expected_species="monstera_deliciosa")
    assert s.id == "test_sample"


def test_sample_empty_expected() -> None:
    s = Sample(id="s", expected_species="")
    assert s.expected_species is None


def test_validate_catalog() -> None:
    result = validate_catalog()
    assert result["total"] >= 5
    assert result["valid"] >= 0
    assert result["invalid"] >= 0
    assert "errors" in result


def test_validate_sample_dict_good() -> None:
    errors = validate_sample_dict({"id": "s1", "tags": ["a", "b"]})
    assert len(errors) == 0


def test_validate_sample_dict_bad_none() -> None:
    errors = validate_sample_dict({"id": None})
    assert len(errors) > 0


def test_validate_species_file_exists() -> None:
    errors = validate_species_file("data/species/snake_plant.json")
    assert len(errors) == 0
