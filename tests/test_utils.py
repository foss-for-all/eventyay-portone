from decimal import Decimal

import pytest

from eventyay_portone.utils import (
    PAYPAL,
    easy_pay_params,
    krw_to_usd_minor_units,
    parse_method,
)

# Framework-independent tests only -- these run against a plain venv with no Django settings, no DB,
# no eventyay app registry. The remaining pretix-portone tests (method_choices/paypal_channel_key/
# naverpay_channel_key/paypal_stc_fields) need an `env` fixture (a real Event+Order pair) and are not
# ported yet -- they require eventyay's own pytest-django conftest.py conventions, which weren't
# researched as part of this port. See PORTING_NOTES.rst.


def test_easy_pay_params_naverpay_and_tosspay_require_available_pay_methods():
    for provider in ("NAVERPAY", "TOSSPAY"):
        params = easy_pay_params(provider)
        assert params["easyPayProvider"] == provider
        assert params["availablePayMethods"] == ["CARD"]


def test_easy_pay_params_kakaopay_has_no_available_pay_methods():
    params = easy_pay_params("KAKAOPAY")
    assert params == {"easyPayProvider": "KAKAOPAY"}


@pytest.mark.parametrize(
    "krw,rate,expected_cents",
    [
        (Decimal("15000"), Decimal("1500"), 1000),
        (Decimal("10000"), Decimal("1300"), 769),
        (Decimal("1"), Decimal("1300"), 0),
    ],
)
def test_krw_to_usd_minor_units(krw, rate, expected_cents):
    assert krw_to_usd_minor_units(krw, rate) == expected_cents


def test_parse_method_paypal_has_no_pay_method_or_easy_pay_provider():
    assert parse_method(PAYPAL) == (None, None)


def test_parse_method_card_and_easy_pay_unchanged():
    assert parse_method("CARD") == ("CARD", None)
    assert parse_method("EASY_PAY:KAKAOPAY") == ("EASY_PAY", "KAKAOPAY")
    assert parse_method(None) == (None, None)
