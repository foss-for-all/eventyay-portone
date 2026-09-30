from types import SimpleNamespace

import pytest
from django.http import HttpResponse
from django.test import RequestFactory
from eventyay.multidomain.urlreverse import eventreverse
from eventyay.presale.signals import process_response

from eventyay_portone.signals import signal_process_response


def _resolved(namespace, url_name):
    return SimpleNamespace(namespace=namespace, url_name=url_name)


@pytest.mark.django_db
def test_csp_relaxed_via_real_signal_dispatch(env):
    # Every other test in this file calls signal_process_response directly and monkeypatches `resolve`,
    # which never proves apps.py actually connects it to eventyay's real process_response signal, nor
    # that the real Django URL resolver classifies our checkout URL the way we assume. This test sends
    # the real signal against a real request path instead.
    event, order = env
    payment = order.payments.create(provider="portone", amount=order.total)
    hash_ = order.tagged_secret(f"plugins:eventyay_portone:checkout:{payment.pk}")
    path = eventreverse(
        event,
        "plugins:eventyay_portone:checkout",
        kwargs={"order": order.code, "payment": payment.pk, "hash": hash_},
    )
    request = RequestFactory().get(path)
    request.path_info = path

    results = process_response.send(sender=event, request=request, response=HttpResponse())

    # eventyay's SecurityMiddleware (not this signal) turns _csp_update into the actual header, so a
    # signal-dispatch test can only assert that our receiver ran and set the private attribute -- not the
    # header itself. The real end-to-end header assertion lives in test_views.py's client-fixture tests,
    # which run through the full middleware stack.
    csp_updates = [getattr(resp, "_csp_update", None) for _, resp in results]
    csp_updates = [c for c in csp_updates if c]
    assert csp_updates
    assert "https://cdn.portone.io" in csp_updates[0]["script-src"]


@pytest.mark.django_db
def test_csp_relaxed_on_our_checkout_view(monkeypatch):
    monkeypatch.setattr(
        "eventyay_portone.signals.resolve",
        lambda path: _resolved("plugins:eventyay_portone", "checkout"),
    )
    response = HttpResponse()

    result = signal_process_response(sender=None, request=SimpleNamespace(path_info="/x/"), response=response)

    csp = result._csp_update
    assert "https://cdn.portone.io" in csp["script-src"]
    assert "https://api.portone.io" in csp["connect-src"]
    # The domestic PG payment window (e.g. Nice Payments' card-entry driver) is embedded as an iframe
    # from this domain -- missed in earlier verification (a headless Chromium pass reported the iframe
    # present in the DOM with no console violation, but the blank screenshot that caused was actually
    # this CSP block, not a headless rendering limitation as first assumed) and only caught when a real
    # user hit the real CSP violation in Firefox trying to complete an actual test payment.
    assert "https://checkout-service.prod.iamport.co" in csp["frame-src"]


@pytest.mark.django_db
def test_csp_update_preserves_other_receivers_directives(monkeypatch):
    # If another receiver on this same signal already set response._csp_update (e.g. eventyay's own
    # DomainMiddleware, which sets a distinct 'form-action' key -- see
    # eventyay.common.middleware.domains.DomainMiddleware.process_response), ours must not blow that key
    # away wholesale. Note this is a shallow per-key merge, same as that precedent: it does not union list
    # values within a key both receivers happen to touch, since no other receiver in eventyay currently
    # touches script-src/connect-src/frame-src for events.
    monkeypatch.setattr(
        "eventyay_portone.signals.resolve",
        lambda path: _resolved("plugins:eventyay_portone", "checkout"),
    )
    response = HttpResponse()
    response._csp_update = {"form-action": ["https://example.org"]}

    result = signal_process_response(sender=None, request=SimpleNamespace(path_info="/x/"), response=response)

    assert "https://example.org" in result._csp_update["form-action"]
    assert "https://cdn.portone.io" in result._csp_update["script-src"]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "namespace,url_name",
    [
        ("plugins:eventyay_portone", "return"),
        ("plugins:eventyay_portone", "webhook"),
        ("presale", "event.index"),
        # Same url_name as our checkout view, but a different plugin's namespace -- "checkout" is a
        # generic enough name that a collision like this is realistic. The namespace check must not be
        # skipped just because url_name matches.
        ("plugins:otherplugin", "checkout"),
    ],
)
def test_csp_untouched_on_other_views(monkeypatch, namespace, url_name):
    monkeypatch.setattr(
        "eventyay_portone.signals.resolve",
        lambda path: _resolved(namespace, url_name),
    )
    response = HttpResponse()

    result = signal_process_response(sender=None, request=SimpleNamespace(path_info="/x/"), response=response)

    assert getattr(result, "_csp_update", None) is None
