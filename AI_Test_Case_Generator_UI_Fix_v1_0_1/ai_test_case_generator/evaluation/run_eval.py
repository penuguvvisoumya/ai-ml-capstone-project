"""Run deterministic structural checks over a small synthetic story dataset.

These checks measure schema completeness and acceptance-criterion traceability,
not semantic correctness, defect detection effectiveness or model quality.
"""
from __future__ import annotations

import json
from pathlib import Path

from app.api.schemas import GenerateRequest
from app.services.rule_generator import generate_rule_based

ROOT = Path(__file__).resolve().parent


def evaluate_one(payload: dict) -> dict:
    request = GenerateRequest.model_validate(payload)
    result = generate_rule_based(request)
    cases = result.test_cases
    valid_trace = sum(case.acceptance_criterion in request.acceptance_criteria for case in cases)
    unique_titles = len({case.title.strip().lower() for case in cases})
    complete = sum(bool(case.steps) and bool(case.expected_result.strip()) for case in cases)
    return {
        "feature": request.feature_name,
        "acceptance_criteria": result.coverage.total_acceptance_criteria,
        "criteria_covered": result.coverage.covered_acceptance_criteria,
        "criteria_coverage_percent": result.coverage.coverage_percent,
        "test_cases": len(cases),
        "traceable_cases": valid_trace,
        "traceable_case_rate_percent": round(valid_trace / len(cases) * 100, 1) if cases else 0.0,
        "complete_cases": complete,
        "complete_case_rate_percent": round(complete / len(cases) * 100, 1) if cases else 0.0,
        "unique_title_rate_percent": round(unique_titles / len(cases) * 100, 1) if cases else 0.0,
        "test_types": result.coverage.test_cases_by_type,
        "warnings": result.warnings,
    }


def main() -> None:
    dataset = json.loads((ROOT / "evaluation_dataset.json").read_text(encoding="utf-8"))
    results = [evaluate_one(item) for item in dataset]
    total_cases = sum(item["test_cases"] for item in results)
    total_criteria = sum(item["acceptance_criteria"] for item in results)
    covered_criteria = sum(item["criteria_covered"] for item in results)
    traceable_cases = sum(item["traceable_cases"] for item in results)
    complete_cases = sum(item["complete_cases"] for item in results)

    report = {
        "dataset_size": len(results),
        "total_acceptance_criteria": total_criteria,
        "covered_acceptance_criteria": covered_criteria,
        "overall_criteria_coverage_percent": round(covered_criteria / total_criteria * 100, 1) if total_criteria else 0.0,
        "total_test_cases": total_cases,
        "traceable_cases": traceable_cases,
        "traceable_case_rate_percent": round(traceable_cases / total_cases * 100, 1) if total_cases else 0.0,
        "complete_cases": complete_cases,
        "complete_case_rate_percent": round(complete_cases / total_cases * 100, 1) if total_cases else 0.0,
        "per_story_results": results,
    }
    output = ROOT / "evaluation_results.json"
    output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    print("\nInterpretation: this is a structural and traceability evaluation on synthetic examples. It is not expert-rated test quality, semantic coverage, production performance or LLM accuracy.")
    print(f"Saved report: {output.relative_to(ROOT.parent)}")


if __name__ == "__main__":
    main()
