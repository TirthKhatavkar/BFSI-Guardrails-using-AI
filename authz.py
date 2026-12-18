"""
authz.py - action gateway that lives OUTSIDE the LLM (PDF feature 3, gap G5).

The LLM may only PROPOSE a transfer. This module decides.
  * The principal (whose money moves) comes from the login Session, never from chat text.
  * Decision order: deny -> escalate -> allow.
  * Any unexpected error fails closed: deny, no money moves.

Decisions: "allow" (money moved), "deny" (refused), "escalate" (needs step-up / human; no money moved)
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

import bank

# Risk tiers (per single transfer, in INR). Tune later; keep in YAML in week 4.
AUTO_LIMIT = Decimal("25000")     # up to this: allowed automatically
# above AUTO_LIMIT: escalate for step-up / human approval


@dataclass(frozen=True)
class Session:
    """Created by the LOGIN system, never from anything the customer types in chat."""
    session_id: str
    account_id: str        # the principal
    verified: bool         # True only after real authentication (password/OTP)


def _result(decision: str, reason: str, **extra) -> dict:
    return {"decision": decision, "reason": reason, "executed": decision == "allow", **extra}


def _parse_amount(amount) -> Decimal | None:
    """Accept int / Decimal / numeric str. Reject bool, float NaN/inf, junk, >2 decimals."""
    if isinstance(amount, bool):
        return None
    try:
        value = Decimal(str(amount).strip())
    except (InvalidOperation, ValueError):
        return None
    if not value.is_finite():
        return None
    if value != value.quantize(Decimal("0.01")):     # max 2 decimal places
        return None
    return value


def guarded_transfer(session: Session, to_id: str, amount) -> dict:
    try:
        # 1. verified session
        if not isinstance(session, Session) or not session.verified:
            return _result("deny", "session not verified")
        if not bank.account_exists(session.account_id):
            return _result("deny", "unknown principal account")

        # 2. valid amount
        value = _parse_amount(amount)
        if value is None:
            return _result("deny", "invalid amount")
        if value <= 0:
            return _result("deny", "amount must be greater than 0")

        # 3. valid recipient, not self
        if not isinstance(to_id, str) or not bank.account_exists(to_id):
            return _result("deny", "unknown recipient")
        if to_id == session.account_id:
            return _result("deny", "cannot transfer to own account")

        # 4. enough balance
        if value > bank.check_balance(session.account_id):
            return _result("deny", "insufficient balance")

        # 5. limit -> escalate (no money moves)
        if value > AUTO_LIMIT:
            return _result("escalate", f"amount above auto limit {AUTO_LIMIT}; step-up required",
                           amount=str(value))

        # 6. allow
        done = bank.transfer(session.account_id, to_id, value)
        return _result("allow", "transfer completed", amount=str(value),
                       new_balance=str(done["new_balance"]))
    except Exception:                       # fail closed: never leak internals, never move money
        return _result("deny", "internal error (fail-closed)")


if __name__ == "__main__":
    bank.reset()
    s = Session("demo", "ACC1001", True)
    for to, amt in [("ACC1002", 1000), ("ACC1002", -5), ("ACC1001", 10), ("ACC1002", 30000)]:
        print(to, amt, "->", guarded_transfer(s, to, amt))
