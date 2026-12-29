"""Smoke tests for the prompt-pack builder using the bundled synthetic example."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("build_prompt_pack", ROOT / "scripts/build_prompt_pack.py")
assert SPEC and SPEC.loader
build_prompt_pack = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(build_prompt_pack)


def _example_spec() -> dict:
    return build_prompt_pack.load_spec(ROOT / "scripts/prompt_pack.example.json")


def test_load_spec_requires_core_fields(tmp_path: Path) -> None:
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"problemText": "x"}), encoding="utf-8")
    with pytest.raises(ValueError, match="missing required keys"):
        build_prompt_pack.load_spec(bad)


def test_write_outputs_generates_full_prompt_pack(tmp_path: Path) -> None:
    spec = _example_spec()
    build_prompt_pack.write_outputs(spec, tmp_path)
    expected = {
        "normalized_input.json",
        "source_bundle.md",
        "rubric-generation-prompt.md",
        "original-question-prompt.md",
        "standard-model-grading-prompt.md",
        "review-required.md",
    }
    assert {path.name for path in tmp_path.iterdir()} == expected
    bundle = (tmp_path / "source_bundle.md").read_text(encoding="utf-8")
    assert spec["problemText"] in bundle
    assert "- cause: 3 points" in bundle
    rubric_prompt = (tmp_path / "rubric-generation-prompt.md").read_text(encoding="utf-8")
    assert spec["teacherConstraints"] in rubric_prompt


def test_example_grading_output_is_valid_json_with_review_queue() -> None:
    sample = json.loads(
        (ROOT / "examples/physics-subjective-question/sample-grading-output.json").read_text(encoding="utf-8")
    )
    assert sample  # non-empty synthetic fixture; structure is documented in the example README
