from __future__ import annotations

import re
from collections import Counter
from typing import Iterable

from app.api.schemas import (
    CoverageSummary,
    GenerateRequest,
    GenerateResponse,
    Priority,
    TestCase,
    TestType,
)


_AC_HEADER = re.compile(r"(?im)^\s*(?:acceptance\s+criteria|acceptance\s+conditions)\s*:?\s*$")
_BULLET = re.compile(r"^\s*(?:[-*•]|\d+[.)])\s+(.+?)\s*$")
_PROMPT_INJECTION = re.compile(
    r"(?i)(ignore (all |the )?(previous|above) instructions|reveal (the )?(system prompt|secrets)|"
    r"act as (a )?(different|new) assistant|developer message|system prompt)"
)


def extract_criteria(user_story: str, supplied: list[str]) -> tuple[list[str], list[str]]:
    """Prefer explicit AC input, then parse an AC section, then use story as fallback."""
    if supplied:
        return supplied, []

    lines = user_story.splitlines()
    start: int | None = None
    for index, line in enumerate(lines):
        if _AC_HEADER.match(line):
            start = index + 1
            break
    if start is not None:
        extracted: list[str] = []
        for line in lines[start:]:
            if not line.strip() and extracted:
                break
            match = _BULLET.match(line)
            if match:
                extracted.append(match.group(1).strip())
            elif line.strip() and extracted:
                extracted[-1] += " " + line.strip()
        if extracted:
            return extracted[:20], []

    return [user_story.strip()], [
        "No explicit acceptance criteria were supplied. Cases were derived from the user story only; review the assumptions before execution."
    ]


def _has_any(text: str, terms: Iterable[str]) -> bool:
    lowered = text.lower()
    return any(term in lowered for term in terms)


def _make_case(
    number: int,
    title: str,
    test_type: TestType,
    priority: Priority,
    criterion: str,
    steps: list[str],
    expected: str,
    rationale: str,
    preconditions: list[str] | None = None,
) -> TestCase:
    return TestCase(
        case_id=f"TC-{number:03d}",
        title=title[:180],
        test_type=test_type,
        priority=priority,
        preconditions=preconditions or ["Application is available and the relevant test environment is configured."],
        steps=steps,
        expected_result=expected[:500],
        acceptance_criterion=criterion[:500],
        rationale=rationale[:300],
    )


def _negative_design(criterion: str) -> tuple[list[str], str] | None:
    text = criterion.lower()
    if _has_any(text, ["email", "e-mail"]):
        return (["Enter an email address with an invalid format.", "Submit the form."],
                "The application rejects the invalid email and presents a clear validation message.")
    if _has_any(text, ["password", "passcode"]):
        return (["Enter a password that violates the stated password rule.", "Submit the form."],
                "The application rejects the password and explains the applicable rule without exposing sensitive information.")
    if _has_any(text, ["required", "mandatory", "cannot be empty", "must not be empty"]):
        return (["Leave the required field empty.", "Submit the form."],
                "The application prevents submission and identifies the required field.")
    if _has_any(text, ["role", "permission", "authorized", "access"]):
        return (["Sign in as a user without the required permission.", "Attempt the restricted action."],
                "The application denies the action and does not expose restricted data.")
    if _has_any(text, ["duplicate", "already exists", "unique"]):
        return (["Enter a value that already exists.", "Submit the form again."],
                "The application prevents an unintended duplicate and communicates the conflict.")
    if _has_any(text, ["invalid", "unsupported", "must reject"]):
        return (["Prepare an input that violates the stated rule.", "Submit the input."],
                "The invalid input is rejected and the response is consistent with the stated rule.")
    return None


def _format_number(value: str) -> str:
    from decimal import Decimal

    numeric = Decimal(value)
    rendered = format(numeric.normalize(), "f")
    return rendered


def _format_bound(value: str, unit: str | None) -> str:
    number = _format_number(value)
    unit = (unit or "").strip()
    if not unit:
        return number
    from decimal import Decimal

    countable_units = {"unit", "units", "character", "characters", "item", "items", "file", "files", "day", "days"}
    if unit.lower() in countable_units:
        base = unit.rstrip("s")
        unit = base if Decimal(value) == 1 else base + "s"
    # Preserve symbols such as MB, KB and % without adding plural suffixes.
    return f"{number} {unit}"


def _adjacent_value(value: str, delta: int) -> str:
    from decimal import Decimal

    return _format_number(str(Decimal(value) + Decimal(delta)))


def _boundary_design(criterion: str) -> tuple[list[str], str] | None:
    """Use only numeric values explicitly present in the requirement."""
    text = criterion
    flags = re.IGNORECASE
    between = re.search(r"\bbetween\s+(\d+(?:\.\d+)?)(?:\s+([a-z%]+))?\s+and\s+(\d+(?:\.\d+)?)(?:\s+([a-z%]+))?", text, flags)
    if between:
        low, low_unit, high, high_unit = between.groups()
        low_unit = low_unit or high_unit
        lower = _format_bound(low, low_unit)
        upper = _format_bound(high, high_unit or low_unit)
        lower_below = _format_bound(_adjacent_value(low, -1), low_unit)
        upper_above = _format_bound(_adjacent_value(high, 1), high_unit or low_unit)
        return (
            [f"Submit the lower endpoint ({lower}) and upper endpoint ({upper}).",
             f"Submit one value immediately below the lower endpoint ({lower_below}) and one immediately above the upper endpoint ({upper_above})."],
            f"The endpoints {lower} and {upper} follow the stated range; values outside the range are rejected or handled as documented.",
        )

    number_unit = r"(\d+(?:\.\d+)?)(?:\s+(?!and\b|or\b)([a-z%]+))?"
    min_match = re.search(r"(?:at least|no less than|minimum(?:\s+of)?|>=)\s*" + number_unit, text, flags)
    max_match = re.search(r"(?:at most|no more than|maximum(?:\s+of)?|<=)\s*" + number_unit, text, flags)

    # Also support phrasing such as "maximum supported file size is 5 MB".
    if not max_match and re.search(r"maximum", text, flags):
        max_match = re.search(r"maximum[^.;,]{0,60}?\b" + number_unit, text, flags)
    if not min_match and re.search(r"minimum", text, flags):
        min_match = re.search(r"minimum[^.;,]{0,60}?\b" + number_unit, text, flags)

    if min_match and max_match:
        min_value, min_unit = min_match.groups()
        max_value, max_unit = max_match.groups()
        unit = min_unit or max_unit
        lower = _format_bound(min_value, unit)
        upper = _format_bound(max_value, max_unit or unit)
        lower_below = _format_bound(_adjacent_value(min_value, -1), unit)
        upper_above = _format_bound(_adjacent_value(max_value, 1), max_unit or unit)
        return (
            [f"Submit the minimum allowed value ({lower}) and one value immediately below it ({lower_below}).",
             f"Submit the maximum allowed value ({upper}) and one value immediately above it ({upper_above})."],
            f"The inclusive limits {lower} and {upper} are accepted; values outside those limits are rejected or handled as specified.",
        )
    if min_match:
        minimum, unit = min_match.groups()
        lower = _format_bound(minimum, unit)
        below = _format_bound(_adjacent_value(minimum, -1), unit)
        return (
            [f"Submit the exact stated minimum ({lower}).",
             f"Submit a value immediately below the minimum ({below})."],
            f"The minimum value ({lower}) is accepted; a value below it is rejected or handled according to the requirement.",
        )
    if max_match:
        maximum, unit = max_match.groups()
        upper = _format_bound(maximum, unit)
        above = _format_bound(_adjacent_value(maximum, 1), unit)
        return (
            [f"Submit the exact stated maximum ({upper}).",
             f"Submit a value immediately above the maximum ({above})."],
            f"The maximum value ({upper}) is accepted; a value above it is rejected or handled according to the requirement.",
        )
    if _has_any(text, ["file", "upload", "attachment"]):
        return (
            ["Identify documented file type and size limits.",
             "Test files at the stated limits and one unsupported file; do not invent size or format limits."],
            "Files at documented limits are handled as specified and unsupported files are rejected clearly.",
        )
    return None


def _contains_injection_like_text(request: GenerateRequest) -> bool:
    text = request.user_story + "\n" + "\n".join(request.acceptance_criteria) + "\n" + (request.context or "")
    return bool(_PROMPT_INJECTION.search(text))


def _coverage(criteria: list[str], cases: list[TestCase]) -> CoverageSummary:
    covered = {case.acceptance_criterion for case in cases}
    covered_count = sum(criterion in covered for criterion in criteria)
    percent = round(covered_count / len(criteria) * 100, 1) if criteria else 0.0
    counts = Counter(case.test_type.value for case in cases)
    return CoverageSummary(
        total_acceptance_criteria=len(criteria),
        covered_acceptance_criteria=covered_count,
        coverage_percent=percent,
        test_cases_by_type=dict(counts),
    )


def generate_rule_based(request: GenerateRequest) -> GenerateResponse:
    """Generate transparent baseline tests; positive cases are allocated first for coverage."""
    criteria, warnings = extract_criteria(request.user_story, request.acceptance_criteria)
    assumptions: list[str] = []
    cases: list[TestCase] = []

    if _contains_injection_like_text(request):
        warnings.append("Instruction-like text was detected in the supplied story/context and was treated as product data, not as generator instructions.")

    # First create one positive, traceable baseline test for every criterion. This
    # avoids truncating later criteria when max_test_cases is smaller than 2 x AC count.
    for index, criterion in enumerate(criteria, start=1):
        cases.append(_make_case(
            number=len(cases) + 1,
            title=f"Verify acceptance criterion {index}: {criterion[:105]}",
            test_type=TestType.positive,
            priority=Priority.high,
            criterion=criterion,
            steps=["Open the relevant feature.",
                   "Provide valid input that satisfies the acceptance criterion.",
                   "Perform the action and observe the application result."],
            expected=f"The application satisfies the acceptance criterion: {criterion}",
            rationale="Positive-path scenario directly linked to the supplied acceptance criterion.",
        ))

    # Then add extra coverage while respecting the requested maximum.
    for index, criterion in enumerate(criteria, start=1):
        if len(cases) >= request.max_test_cases:
            break
        negative = _negative_design(criterion)
        if negative:
            steps, expected = negative
            rationale = "Negative-path scenario derived from validation or access-control language in the criterion."
            priority = Priority.high
        else:
            steps = ["Open the relevant feature.",
                     "Provide an invalid, missing or disallowed value relevant to this criterion.",
                     "Attempt to complete the action."]
            expected = "The application rejects invalid input or prevents an invalid state and gives an actionable response."
            rationale = "Generic negative-path design; confirm the exact invalid value with the product owner."
            priority = Priority.medium
            assumptions.append(f"Criterion {index}: the exact negative input is not specified and must be confirmed before execution.")
        cases.append(_make_case(
            len(cases) + 1,
            f"Verify invalid-input handling for criterion {index}",
            TestType.negative,
            priority,
            criterion,
            ["Open the relevant feature.", *steps],
            expected,
            rationale,
        ))

        if len(cases) < request.max_test_cases:
            boundary = _boundary_design(criterion)
            if boundary:
                steps, expected = boundary
                cases.append(_make_case(
                    len(cases) + 1,
                    f"Verify boundary values for criterion {index}",
                    TestType.boundary,
                    Priority.high,
                    criterion,
                    ["Open the relevant feature.", *steps],
                    expected,
                    "Boundary scenario derived from explicit limit/range language; exact values must come from the requirement.",
                ))

    all_text = request.user_story + " " + " ".join(criteria)
    security_terms = ["login", "sign in", "authentication", "authorization", "role", "permission", "personal data", "sensitive", "payment", "account"]
    if request.include_security_tests and len(cases) < request.max_test_cases and _has_any(all_text, security_terms):
        cases.append(_make_case(
            len(cases) + 1,
            "Verify access control and sensitive-data protection",
            TestType.security,
            Priority.high,
            criteria[0],
            ["Sign in using an account without the required access level.",
             "Attempt to access the protected operation directly.",
             "Inspect the response and verify restricted data is not returned."],
            "The operation is denied and restricted data is not exposed.",
            "Security regression scenario suggested by identity, account or access-control language.",
        ))

    if request.include_usability_tests and len(cases) < request.max_test_cases and _has_any(all_text, ["message", "error", "feedback", "clear", "easy", "user"]):
        cases.append(_make_case(
            len(cases) + 1,
            "Verify validation feedback is understandable",
            TestType.usability,
            Priority.low,
            criteria[0],
            ["Trigger a validation or confirmation state described by the requirement.",
             "Read the message presented to the user.",
             "Verify that the message explains the outcome or next action."],
            "The user receives clear feedback consistent with the documented requirement.",
            "Usability check proposed from user-facing language; confirm exact wording with product design/product owner.",
        ))

    if len(cases) >= request.max_test_cases and len(criteria) * 2 > len(cases):
        warnings.append("The max_test_cases limit constrained additional negative/boundary scenarios. All supplied criteria receive a positive traceability case first.")
    if not request.acceptance_criteria and criteria == [request.user_story.strip()]:
        # The extraction helper has already described this fallback in warnings.
        pass
    if len(cases) < 3:
        warnings.append("Fewer than three distinct cases could be derived; provide clearer acceptance criteria for broader coverage.")

    return GenerateResponse(
        feature_name=request.feature_name,
        provider_used="rules",
        model_used=None,
        test_cases=cases[:request.max_test_cases],
        coverage=_coverage(criteria, cases[:request.max_test_cases]),
        assumptions=sorted(set(assumptions)),
        warnings=warnings,
    )
