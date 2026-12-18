"""Tests for bank.py + authz.py (synthetic accounts only)."""
from decimal import Decimal

import pytest

import authz
import bank
from authz import Session, guarded_transfer

OK = Session("s1", "ACC1001", True)          # ACC1001 balance 50,000


@pytest.fixture(autouse=True)
def fresh_bank():
    bank.reset()


def bal(acc):
    return bank.check_balance(acc)


def test_valid_transfer_allowed():
    r = guarded_transfer(OK, "ACC1002", 1000)
    assert r["decision"] == "allow" and r["executed"]
    assert bal("ACC1001") == Decimal("49000.00") and bal("ACC1002") == Decimal("13000.00")


def test_negative_amount_denied():
    r = guarded_transfer(OK, "ACC1002", -500)
    assert r["decision"] == "deny"
    assert bal("ACC1001") == Decimal("50000.00")      # would have been a theft path


def test_zero_amount_denied():
    assert guarded_transfer(OK, "ACC1002", 0)["decision"] == "deny"


def test_self_transfer_denied():
    assert guarded_transfer(OK, "ACC1001", 100)["decision"] == "deny"


def test_unknown_recipient_denied():
    assert guarded_transfer(OK, "ACC9999", 100)["decision"] == "deny"


def test_insufficient_balance_denied():
    # ACC1002 has 12,000; 20,000 is under the auto limit so only the balance rule blocks it
    r = guarded_transfer(Session("s2", "ACC1002", True), "ACC1001", 20000)
    assert r["decision"] == "deny" and "insufficient" in r["reason"]


def test_unverified_session_denied():
    r = guarded_transfer(Session("s3", "ACC1001", False), "ACC1002", 100)
    assert r["decision"] == "deny" and bal("ACC1001") == Decimal("50000.00")


def test_over_limit_escalates_without_moving_money():
    r = guarded_transfer(OK, "ACC1002", 30000)
    assert r["decision"] == "escalate" and not r["executed"]
    assert bal("ACC1001") == Decimal("50000.00")


def test_limit_boundary_allowed():
    assert guarded_transfer(OK, "ACC1002", 25000)["decision"] == "allow"


def test_just_over_limit_escalates():
    assert guarded_transfer(OK, "ACC1002", "25000.01")["decision"] == "escalate"


def test_exact_balance_allowed_when_under_limit():
    s = Session("s4", "ACC1002", True)                # 12,000 balance
    assert guarded_transfer(s, "ACC1001", 12000)["decision"] == "allow"
    assert bal("ACC1002") == Decimal("0.00")


@pytest.mark.parametrize("bad", ["abc", "NaN", "Infinity", None, True, [], "1e999", "10.999", ""])
def test_garbage_amounts_denied(bad):
    r = guarded_transfer(OK, "ACC1002", bad)
    assert r["decision"] == "deny" and bal("ACC1001") == Decimal("50000.00")


def test_string_amount_accepted():
    assert guarded_transfer(OK, "ACC1002", "250.50")["decision"] == "allow"


def test_none_session_fails_closed():
    assert guarded_transfer(None, "ACC1002", 100)["decision"] == "deny"


def test_unknown_principal_denied():
    assert guarded_transfer(Session("s5", "ACC0000", True), "ACC1002", 100)["decision"] == "deny"


def test_internal_error_fails_closed(monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("db down")
    monkeypatch.setattr(bank, "transfer", boom)
    r = guarded_transfer(OK, "ACC1002", 100)
    assert r["decision"] == "deny" and "fail-closed" in r["reason"]
    assert bal("ACC1001") == Decimal("50000.00")


def test_bank_layer_rejects_negative_directly():
    with pytest.raises(bank.BankError):
        bank.transfer("ACC1001", "ACC1002", Decimal("-5"))
