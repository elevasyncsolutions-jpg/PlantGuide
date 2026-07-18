from __future__ import annotations

from pathlib import Path

from plantguide.care.cards import care_card_for_species
from plantguide.data.loader import load_sample
from plantguide.models.toy import ToyPlantIdentifier, tags_from_text


def identify_from_tags(tags: str | list[str], top_k: int = 3, with_care: bool = True) -> dict:
    if isinstance(tags, str):
        tag_list = tags_from_text(tags)
    else:
        tag_list = [str(t).strip() for t in tags if str(t).strip()]
    matches = ToyPlantIdentifier().identify(tag_list, top_k=top_k)
    result: dict = {
        "query_tags": tag_list,
        "matches": matches,
        "model": "ToyPlantIdentifier",
    }
    if with_care and matches:
        top = matches[0]
        result["top_care"] = care_card_for_species(str(top["species_id"]))
        result["top_species_id"] = top.get("species_id")
    return result


def identify_from_sample(path: Path, top_k: int = 3) -> dict:
    sample = load_sample(path)
    result = identify_from_tags(sample.get("tags") or [], top_k=top_k)
    result["sample_id"] = sample.get("id")
    result["source"] = str(path)
    expected = sample.get("expected_species")
    if expected and result.get("matches"):
        top_id = str(result["matches"][0].get("species_id") or "").lower()
        result["expected_species"] = expected
        result["hit_top1"] = top_id == str(expected).lower()
    return result


def identify_from_image(path: Path, top_k: int = 3, with_care: bool = True) -> dict:
    """Photo → tags → species ranking + care card (offline demo vision)."""
    from plantguide.identify.vision import identify_from_image as _from_image

    return _from_image(path, top_k=top_k, with_care=with_care)

def identify_batch(top_k: int = 3) -> dict:
    """Run identify on all sample files and return summary."""
    from plantguide.data.loader import list_sample_files, load_sample
    results = []
    hits = 0
    files = list_sample_files()
    for path in files:
        try:
            sample = load_sample(path)
            tags = sample.get("tags") or []
            r = identify_from_tags(tags, top_k=top_k)
            r["sample_id"] = sample.get("id")
            r["source"] = str(path)
            expected = sample.get("expected_species")
            if expected and r.get("matches"):
                top_id = str(r["matches"][0].get("species_id") or "").lower()
                r["expected_species"] = expected
                r["hit_top1"] = top_id == str(expected).lower()
                if r["hit_top1"]:
                    hits += 1
            results.append(r)
        except Exception as exc:
            results.append({"sample_id": path.stem, "source": str(path), "error": str(exc)})
    return {
        "total": len(files),
        "top1_hits": hits,
        "top1_accuracy": round(hits / len(files), 3) if files else 0.0,
        "results": results,
    }
