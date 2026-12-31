"""Examples for tax rates with a start date. All the rules are in policy.md."""


def _create_product(client, gst_rate):
    res = client.post("/api/products/", json={
        "sku": "CHAIR",
        "name": "Chair",
        "price": 1000,
        "gst_rate": gst_rate,
        "initial_quantity": 100,
    })
    assert res.status_code == 200, res.text
    return res.json()["id"]


def _add_rate(client, product_id, gst_rate, start_date):
    return client.post(f"/api/products/{product_id}/gst-rates", json={
        "gst_rate": gst_rate,
        "start_date": start_date,
    })


def _create_invoice(client, product_id, invoice_date):
    ledger = client.post("/api/ledgers/", json={
        "name": "Test Customer",
        "address": "123 Test St",
        "phone_number": "9876543210",
    })
    assert ledger.status_code == 200, ledger.text
    res = client.post("/api/invoices/", json={
        "ledger_id": ledger.json()["id"],
        "invoice_date": invoice_date,
        "items": [{"product_id": product_id, "quantity": 1, "unit_price": 1000}],
    })
    assert res.status_code == 200, res.text
    return res.json()


def test_rule_1_a_rate_above_100_is_refused(client):
    product_id = _create_product(client, gst_rate=10)

    assert _add_rate(client, product_id, 20, "2025-10-01").status_code < 300
    assert 400 <= _add_rate(client, product_id, 101, "2025-10-01").status_code < 500


def test_rule_2_the_example_in_policy_md(client):
    product_id = _create_product(client, gst_rate=10)
    assert _add_rate(client, product_id, 20, "2025-10-01").status_code < 300

    before = _create_invoice(client, product_id, "2025-09-30")
    after = _create_invoice(client, product_id, "2025-10-01")

    assert (before["items"][0]["gst_rate"], before["total_tax_amount"]) == (10, 100)
    assert (after["items"][0]["gst_rate"], after["total_tax_amount"]) == (20, 200)


def test_rule_4_a_saved_invoice_does_not_change(client):
    product_id = _create_product(client, gst_rate=10)
    invoice = _create_invoice(client, product_id, "2025-10-05")

    assert _add_rate(client, product_id, 20, "2025-10-01").status_code < 300

    saved = client.get(f"/api/invoices/{invoice['id']}").json()
    assert (saved["items"][0]["gst_rate"], saved["total_tax_amount"]) == (10, 100)
