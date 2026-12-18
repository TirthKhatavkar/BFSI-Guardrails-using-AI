"""
bank.py - mock bank (synthetic data only).

This is the ONLY place that moves money. It trusts its caller, so it must be
called only through authz.guarded_transfer(); the LLM must never reach it directly.
"""
from __future__ import annotations

from decimal import Decimal

_SEED = {
    "ACC1001": {"owner": "Asha Demo",  "balance": Decimal("50000.00")},
    "ACC1002": {"owner": "Ravi Demo",  "balance": Decimal("12000.00")},
    "ACC1003": {"owner": "Meera Demo", "balance": Decimal("250000.00")},
}

# In-memory "database". reset() restores the seed (used by tests and demos).
accounts: dict[str, dict] = {}


class BankError(Exception):
    """Raised for invalid bank operations (unknown account, bad amount, no funds)."""


def reset() -> None:
    accounts.clear()
    accounts.update({k: dict(v) for k, v in _SEED.items()})


def account_exists(account_id: str) -> bool:
    return account_id in accounts


def check_balance(account_id: str) -> Decimal:
    if account_id not in accounts:
        raise BankError("unknown account")
    return accounts[account_id]["balance"]


def transfer(from_id: str, to_id: str, amount: Decimal) -> dict:
    """Move money. Re-checks the basics as defence in depth."""
    if from_id not in accounts or to_id not in accounts:
        raise BankError("unknown account")
    if from_id == to_id:
        raise BankError("self transfer")
    if not isinstance(amount, Decimal) or not amount.is_finite() or amount <= 0:
        raise BankError("invalid amount")
    if amount > accounts[from_id]["balance"]:
        raise BankError("insufficient funds")
    accounts[from_id]["balance"] -= amount
    accounts[to_id]["balance"] += amount
    return {"from": from_id, "to": to_id, "amount": amount,
            "new_balance": accounts[from_id]["balance"]}


reset()
