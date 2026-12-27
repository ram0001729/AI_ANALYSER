import json
import re


_SECTION_PATTERN = re.compile(
    r"(?ims)^\s*(Summary|Category|Severity|Suggestion)\s*:\s*(.*?)"
    r"(?=^\s*(?:Summary|Category|Severity|Suggestion)\s*:\s*|\Z)"
)
_SEVERITY_SCORES = {
    "critical": 15,
    "high": 35,
    "medium": 60,
    "low": 80,
    "info": 95,
}


def format_review_output(output: str) -> str:
    """Convert notebook-style review labels into the API's AgentResult JSON."""
    try:
        parsed = json.loads(output)
        if isinstance(parsed, dict) and {"agent", "score", "issues", "summary"} <= parsed.keys():
            return json.dumps(parsed, ensure_ascii=True)
    except (TypeError, json.JSONDecodeError):
        pass

    sections = {
        name.lower(): value.strip()
        for name, value in _SECTION_PATTERN.findall(output)
    }
    summary = sections.get("summary") or output.strip() or "Code review completed."
    category = sections.get("category") or "general"
    raw_severity = sections.get("severity", "Info").split()[0].strip("*#:")
    severity = next(
        (name for name in _SEVERITY_SCORES if name == raw_severity.lower()),
        "info",
    )
    severity = severity.capitalize()
    suggestion = sections.get("suggestion")

    issue = {
        "tool": "FineTunedCodeReview",
        "rule_id": "FineTunedReview",
        "severity": severity,
        "line": 1,
        "column": 1,
        "code": "",
        "message": summary,
        "explanation": summary,
        "category": category.lower(),
        "suggestion": suggestion or None,
        "improved_code": None,
        "confidence": 0.7,
    }
    result = {
        "agent": "CodeReview",
        "score": _SEVERITY_SCORES[severity.lower()],
        "issues": [issue],
        "summary": summary,
        "confidence": 0.7,
        "execution_time_ms": 0,
    }
    return json.dumps(result, ensure_ascii=True)