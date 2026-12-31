"""What the original app does with the tax rate today. The tests describe the app; they do not say it is right.

One product costs 1000 and has 5% tax. A bill is made with a date 30 days ago. Then the product's rate becomes 18%.
"""
from datetime import datetime, timedelta

import pytest

TODAY = datetime.utcnow().date()
OLD, LATE = str(TODAY - timedelta(days=30)), str(TODAY - timedelta(days=16))
PRODUCT = {"sku": "CHAIR", "name": "Chair", "price": 1000, "gst_rate": 5, "initial_quantity": 100}


def bill_data(shop, date=None, **more):
    data = {"ledger_id": shop["ledger"], "items": [{"product_id": shop["product"], "quantity": 1, "unit_price": 1000}]}
    return data | ({"invoice_date": date} if date else {}) | more


def show(what, bill):
    item = bill["items"][0]
    print(f"RESULT {what}: date {bill['invoice_date'][:10]}, rate {item['gst_rate']:g}%, unit price {item['unit_price']:g}, "
          f"tax {bill['total_tax_amount']:g}, total {bill['total_amount']:g}")
    return item["gst_rate"], bill["total_tax_amount"]


def stock(client):
    return client.get("/api/products/with-inventory").json()["items"][0]["current_stock"]


@pytest.fixture
def shop(client):
    ledger = client.post("/api/ledgers/", json={"name": "Asha", "address": "Pune", "phone_number": "9999999999"}).json()
    ids = {"ledger": ledger["id"], "product": client.post("/api/products/", json=PRODUCT).json()["id"]}
    ids["old"] = client.post("/api/invoices/", json=bill_data(ids, OLD)).json()
    ids["old_incl"] = client.post("/api/invoices/", json=bill_data(ids, OLD, tax_inclusive=True)).json()
    assert show("0. old bill, made at 5%", ids["old"]) == (5, 50)
    changed = client.put(f"/api/products/{ids['product']}", json=PRODUCT | {"gst_rate": 18})
    assert changed.json()["gst_rate"] == 18
    return ids


def test_create_after_the_rate_changed(client, shop):
    assert show("1a. new bill, dated today", client.post("/api/invoices/", json=bill_data(shop, str(TODAY))).json()) == (18, 180)
    assert show("1b. new bill with a date before the change", client.post("/api/invoices/", json=bill_data(shop, LATE)).json()) == (18, 180)
    no_date = client.post("/api/invoices/", json=bill_data(shop)).json()
    assert show("1c. new bill, no date sent", no_date) == (18, 180) and no_date["invoice_date"][:10] == str(TODAY)
    assert show("1d. purchase bill", client.post("/api/invoices/", json=bill_data(shop, str(TODAY), voucher_type="purchase")).json()) == (18, 180)


def test_edit_only_the_notes_of_an_old_bill(client, shop):
    url = f"/api/invoices/{shop['old']['id']}"
    assert show("2a. old bill, only notes edited", client.put(url, json=bill_data(shop, OLD, reference_notes="call first")).json()) == (18, 180)
    no_date = client.put(url, json=bill_data(shop, reference_notes="call first")).json()
    assert show("2b. old bill, notes edited, no date sent", no_date) == (18, 180) and no_date["invoice_date"][:10] == OLD


def test_duplicate_an_old_bill(client, shop):
    before = stock(client)
    for what, bill in (("3a. duplicate", shop["old"]), ("3b. duplicate, tax-inclusive bill", shop["old_incl"])):
        copy_id = client.post(f"/api/invoices/{bill['id']}/duplicate").json()["id"]
        copy = client.get(f"/api/invoices/{copy_id}").json()
        assert show(what, copy)[0] == 5 and copy["invoice_date"][:10] == str(TODAY)
    print(f"RESULT 3c. stock before and after the two duplicates: {before:g}, {stock(client):g}")


def test_credit_note_for_an_old_bill(client, shop):
    old = shop["old"]
    note = client.post("/api/credit-notes/", json={"ledger_id": shop["ledger"], "invoice_ids": [old["id"]], "items": [
        {"invoice_id": old["id"], "invoice_item_id": old["items"][0]["id"], "quantity": 1}]})
    assert note.status_code == 201, note.text
    note = note.json()
    print(f"RESULT 4. credit note: rate {note['items'][0]['gst_rate']:g}%, tax {note['cgst_amount'] + note['sgst_amount']:g}, total {note['total_amount']:g}")
    assert note["items"][0]["gst_rate"] == 5 and note["total_amount"] == 1050


def test_the_old_bill_is_not_touched_by_the_rate_change(client, shop):
    assert show("5. old bill, nobody edited it", client.get(f"/api/invoices/{shop['old']['id']}").json()) == (5, 50)
