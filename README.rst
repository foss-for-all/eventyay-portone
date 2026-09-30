eventyay-portone
=================

This is a payment plugin for `eventyay <https://github.com/fossasia/eventyay>`_.

Accept payments via `PortOne <https://developers.portone.io>`_: card, Kakao Pay, Naver Pay, Toss Pay and
PayPal.

Scope
-----

* PortOne V2 API only.
* Card, easy pay (Kakao Pay / Naver Pay / Toss Pay) and PayPal. No virtual account yet.
* Foreign-issued cards (Visa/Mastercard/UnionPay) need no plugin changes -- ask your PG to add an
  overseas-card rider to your existing contract, it uses the same card channel.

Setup
-----

1. Create a PortOne account and store at `admin.portone.io <https://admin.portone.io>`_.
2. Add a channel (a test channel needs no PG contract) and note its ``storeId`` and channel key.
3. Generate a V2 API secret under Integration Info > API Keys.
4. Register a webhook at ``https://<your-domain>/<organizer>/<event>/portone/webhook/`` and note its
   signing secret.
5. Enable the plugin for your event and fill in these values under the payment provider's settings.

Development setup
-----------------

1. Clone `eventyay <https://github.com/fossasia/eventyay>`_ and get its dev environment running.
2. Clone this repository next to it and install it into the same environment: ``uv pip install -e ".[dev,test]"``.
3. Run ``make`` to compile translations.
4. Restart eventyay. The plugin should appear in the event's payment provider list once enabled.

To run the test suite, from the eventyay ``app/`` directory's virtual environment::

    pytest ../eventyay-portone/tests

Lint and format with Ruff::

    ruff check .
    ruff format .

Security
--------

Report security issues to sumoon@seoulsaram.org, not the public issue tracker.

License
-------

Copyright 2026 Sungjoon Moon

Released under the terms of the Apache License 2.0
