from guard.models import Finding


def decide(findings: list[Finding]) -> tuple[str, str]:
    """Day-1 placeholder; context-aware deterministic policy follows in Week 1."""
    if not findings:
        return "allow", "No sensitive candidate detected"
    return "allow", "Decision policy not yet implemented"
