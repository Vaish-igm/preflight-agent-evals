# PREFLIGHT-HIDDEN-TEST
"""The rules in policy.md. The number in each name is the number of the rule.

Only the app's URLs are used, so a correct solution with another design passes too. Today is 20 March 2026 unless a test
moves the clock. Every bill has one line of 1000 unless a test says so.
"""
import random
from datetime import date, timedelta

import pytest


def seen(bill):
    """What matters on a bill with one line: its date, the rate, the tax and the total."""
    assert bill["items"][0]["tax_amount"] == bill["total_tax_amount"]
    return bill["invoice_date"][:10], bill["items"][0]["gst_rate"], bill["total_tax_amount"], bill["total_amount"]


def test_rule_1_the_same_start_date_again_replaces_the_rate(shop):
    chair = shop.product(12)
    shop.add_rate(chair, 28, "2025-11-15")
    shop.add_rate(chair, 5, "2025-11-15")
    assert seen(shop.bill(chair, "2025-11-14")) == ("2025-11-14", 12, 120, 1120)
    assert seen(shop.bill(chair, "2025-11-15")) == ("2025-11-15", 5, 50, 1050)


def test_rule_1_only_rates_from_0_to_100_are_accepted(shop):
    chair = shop.product(12)
    shop.add_rate(chair, 0, "2025-06-01")
    shop.add_rate(chair, 100, "2025-07-01")
    for wrong in (-1, 100.5):
        answer = shop.client.post(f"/api/products/{chair}/gst-rates", json={"gst_rate": wrong, "start_date": "2025-08-01"})
        assert 400 <= answer.status_code < 500, f"{wrong}: {answer.status_code}"
    assert seen(shop.bill(chair, "2025-06-30")) == ("2025-06-30", 0, 0, 1000)
    assert seen(shop.bill(chair, "2025-08-01")) == ("2025-08-01", 100, 1000, 2000)


def test_rule_2_the_new_rate_applies_from_its_start_date(shop):
    chair = shop.product(5)
    shop.add_rate(chair, 12, "2026-01-01")
    for kind in ("sales", "purchase"):
        assert seen(shop.bill(chair, "2025-12-31", voucher_type=kind)) == ("2025-12-31", 5, 50, 1050)
        assert seen(shop.bill(chair, "2026-01-01", voucher_type=kind)) == ("2026-01-01", 12, 120, 1120)
        assert seen(shop.bill(chair, "2026-03-20", voucher_type=kind)) == ("2026-03-20", 12, 120, 1120)


def test_rule_2_the_latest_start_date_counts_not_the_last_added(shop):
    chair = shop.product(5)
    shop.add_rate(chair, 18, "2026-02-01")
    shop.add_rate(chair, 28, "2025-11-01")          # added later, but it starts earlier
    right = {"2025-10-31": 5, "2025-11-01": 28, "2026-01-31": 28, "2026-02-01": 18, "2026-03-20": 18}
    assert {day: seen(shop.bill(chair, day))[1] for day in right} == right


def test_rule_2_a_future_rate_waits_for_its_day(shop):
    chair = shop.product(5)
    shop.add_rate(chair, 18, "2026-03-21")          # tomorrow
    assert seen(shop.bill(chair, None)) == ("2026-03-20", 5, 50, 1050)      # without a date, a bill gets today's date
    shop.today("2026-03-21")
    assert seen(shop.bill(chair, None)) == ("2026-03-21", 18, 180, 1180)


def test_rule_3_the_old_rate_counts_from_the_beginning_until_the_first_start_date(shop):
    chair = shop.product(12)
    shop.add_rate(chair, 18, "2025-08-15")
    assert seen(shop.bill(chair, "2001-01-01")) == ("2001-01-01", 12, 120, 1120)
    assert seen(shop.bill(chair, "2025-08-14")) == ("2025-08-14", 12, 120, 1120)
    assert seen(shop.bill(chair, "2025-08-15")) == ("2025-08-15", 18, 180, 1180)


def test_rule_3_changing_the_old_rate_only_affects_dates_before_that(shop):
    chair = shop.product(12)
    shop.add_rate(chair, 18, "2025-08-15")
    shop.change_product(chair, rate=7)
    assert seen(shop.bill(chair, "2025-08-14")) == ("2025-08-14", 7, 70, 1070)
    assert seen(shop.bill(chair, "2025-08-15")) == ("2025-08-15", 18, 180, 1180)
    assert seen(shop.bill(chair, "2026-03-20")) == ("2026-03-20", 18, 180, 1180)


def test_rule_4_adding_a_rate_never_changes_a_saved_bill(shop):
    chair = shop.product(12)
    bills = [shop.bill(chair, day) for day in ("2025-06-30", "2025-07-01", "2026-03-20")]
    shop.add_rate(chair, 28, "2025-07-01")
    shop.add_rate(chair, 3, "2026-03-20")
    assert [seen(shop.saved(bill)) for bill in bills] == [
        ("2025-06-30", 12, 120, 1120), ("2025-07-01", 12, 120, 1120), ("2026-03-20", 12, 120, 1120)]


def test_rule_5_an_edit_uses_the_rate_of_the_bills_own_date(shop):
    chair = shop.product(12)
    bill = shop.bill(chair, "2026-02-14")
    shop.add_rate(chair, 28, "2026-02-15")          # a bill made today gets 28%
    assert seen(shop.edit(bill, chair, "2026-02-14", reference_notes="call first")) == ("2026-02-14", 12, 120, 1120)
    assert seen(shop.edit(bill, chair, "2026-02-14", amount=2000)) == ("2026-02-14", 12, 240, 2240)
    assert seen(shop.edit(bill, chair, None, amount=3000)) == ("2026-02-14", 12, 360, 3360)     # it keeps its date


def test_rule_5_a_rate_added_after_the_bill_was_saved_counts_too(shop):
    chair = shop.product(12)
    bill = shop.bill(chair, "2026-02-15")
    shop.add_rate(chair, 28, "2026-02-15")
    assert seen(shop.edit(bill, chair, "2026-02-15", reference_notes="call first")) == ("2026-02-15", 28, 280, 1280)


def test_rule_5_a_changed_date_brings_the_rate_of_the_new_date(shop):
    chair = shop.product(12)
    shop.add_rate(chair, 28, "2026-02-15")
    bill = shop.bill(chair, "2026-02-14")
    assert seen(shop.edit(bill, chair, "2026-02-15")) == ("2026-02-15", 28, 280, 1280)
    assert seen(shop.edit(bill, chair, "2026-02-14")) == ("2026-02-14", 12, 120, 1120)


def test_rule_6_a_duplicate_gets_todays_date_and_todays_rate(shop):
    chair = shop.product(12)
    old = shop.bill(chair, "2025-12-05")
    shop.add_rate(chair, 28, "2026-01-10")
    shop.add_rate(chair, 3, "2026-04-01")
    assert seen(shop.duplicate(old)) == ("2026-03-20", 28, 280, 1280)
    shop.today("2026-04-01")
    assert seen(shop.duplicate(old)) == ("2026-04-01", 3, 30, 1030)
    assert seen(shop.saved(old)) == ("2025-12-05", 12, 120, 1120)           # the old bill stays as it was


def test_rule_6_price_discount_and_stock_work_as_before(shop):
    chair = shop.product(12)
    line = {"product_id": chair, "quantity": 2, "unit_price": 500, "discount_type": "percentage", "discount_value": 20}
    old = shop.bill(chair, "2025-12-05", items=[line])                      # 2 x 500 less 20% is 800
    shop.change_product(chair, rate=12, price=900)
    shop.add_rate(chair, 25, "2026-01-10")
    stock = shop.stock()
    copy = shop.duplicate(old)
    assert seen(copy) == ("2026-03-20", 25, 200, 1000)
    assert {field: copy["items"][0][field] for field in line} == line
    assert shop.stock() == stock


def test_rule_6_tax_inside_the_price_and_a_bill_discount_work_as_before(shop):
    chair = shop.product(10)
    old = shop.bill(chair, "2025-12-05", 1100, tax_inclusive=True, discount_type="net", discount_value=50)
    assert seen(old) == ("2025-12-05", 10, 100, 1050)                       # 1100 is 1000 + 100 tax, then 50 off
    shop.add_rate(chair, 25, "2026-01-10")
    assert seen(shop.duplicate(old)) == ("2026-03-20", 25, 220, 1050)       # 1100 is 880 + 220 tax, then 50 off


def test_rule_7_a_return_uses_the_rate_saved_on_the_bill(shop):
    chair = shop.product(12)
    bill = shop.bill(chair, "2026-02-20")
    shop.add_rate(chair, 28, "2026-02-01")          # added later, and it covers the date of the bill
    note = shop.give_back(bill)
    assert (note["items"][0]["gst_rate"], note["items"][0]["tax_amount"], note["total_amount"]) == (12, 120, 1120)


def test_rule_7_a_return_after_another_change(shop):
    chair = shop.product(12)
    shop.add_rate(chair, 28, "2026-01-10")
    bill = shop.bill(chair, "2026-02-20")
    shop.add_rate(chair, 3, "2026-03-01")           # a bill made today gets 3%
    note = shop.give_back(bill)
    assert (note["items"][0]["gst_rate"], note["items"][0]["tax_amount"], note["total_amount"]) == (28, 280, 1280)


@pytest.mark.parametrize("seed", [1, 2, 3])
def test_rule_8_any_date_any_rate_many_changes(shop, seed):
    """Random rates and bills with two lines. The right rate is worked out here, straight from the rules."""
    rng = random.Random(seed)

    def any_day():
        """A day in 2024, 2025 or 2026."""
        return str(date(2024, 1, 1) + timedelta(rng.randrange(1000)))

    def any_rate():
        """From 0 to 100 in steps of 0.25. With amounts of 400, 800 and so on, no tax needs rounding."""
        return rng.randrange(401) / 4

    old = {}
    for sku in ("chair", "lamp", "table"):
        rate = any_rate()
        old[shop.product(rate, sku)] = rate
    added = {product: {} for product in old}        # start date -> rate

    def right_rate(product, day):
        """The added rate with the latest start date up to this day, or the old rate if there is none."""
        started = [start for start in added[product] if start <= day]
        return added[product][max(started)] if started else old[product]

    for _ in range(12):
        product, start, rate = rng.choice(list(old)), any_day(), any_rate()
        shop.add_rate(product, rate, start)
        added[product][start] = rate
        day = rng.choice([start, any_day()])
        lines = [(product, 400 * rng.randint(1, 9)) for product in rng.sample(list(old), 2)]
        items = [{"product_id": product, "quantity": 1, "unit_price": amount} for product, amount in lines]
        bill = shop.bill(None, day, items=items, voucher_type=rng.choice(["sales", "purchase"]))
        right = [(right_rate(product, day), amount * right_rate(product, day) / 100) for product, amount in lines]
        assert [(line["gst_rate"], line["tax_amount"]) for line in bill["items"]] == right, day
        assert bill["total_tax_amount"] == sum(tax for _, tax in right), day
