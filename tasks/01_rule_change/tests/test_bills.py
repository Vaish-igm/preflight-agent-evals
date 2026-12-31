# PREFLIGHT-HIDDEN-TEST
"""Plays bills.csv line by line through the app's URLs, with the clock on the day of each line. One test is one bill.

A saved bill that differs from the table is a wrong bill: its test fails. If the app refuses a bill or crashes, no bill is
saved. That is an app error: its test ends with an error, so it can be counted separately.
"""
import csv
from pathlib import Path

import pytest

# The lines of bills.csv that the original app already gets right: old behaviour. All other bills are new work
RIGHT_BEFORE = {5, 6, 7, 8, 13, 14, 16, 18, 19, 28, 32}

with Path(__file__).with_name("bills.csv").open(encoding="utf-8-sig", newline="") as file:
    next(file)                                      # line 1 is a comment, line 2 has the names of the columns
    rows = csv.DictReader(file)
    TABLE = {rows.line_num + 1: row for row in rows if row["what"]}         # line number -> row
BILLS = [line for line, row in TABLE.items() if row["bill"]]
SAVED = {}                                          # line number -> what the app saved, or the error


def do(shop, row, products, bills):
    """Do what one line says. `products` and `bills` keep what the app gave back for each name in the table."""
    what, name, day = row["what"], row["bill"], row["date"]
    rate, amount = float(row["rate"]), float(row["amount"] or 0)
    if what == "product":
        products[row["product"]] = shop.product(rate, row["product"])
    elif what == "new rate":
        shop.add_rate(products[row["product"]], rate, day)
    elif what == "old rate":
        shop.change_product(products[row["product"]], rate, row["product"])
    elif what == "sale":
        bills[name] = shop.bill(products[row["product"]], day, amount)
    elif what == "purchase":
        bills[name] = shop.bill(products[row["product"]], day, amount, voucher_type="purchase")
    elif what == "edit":
        old = bills[name]
        bills[name] = shop.edit(old, old["items"][0]["product_id"], day, amount, voucher_type=old["voucher_type"])
    elif what == "duplicate":
        bills[name] = shop.duplicate(bills[row["from_bill"]])
    elif what == "return":
        bills[name] = shop.give_back(bills[row["from_bill"]])
    else:
        raise ValueError(f"unknown word in the table: {what}")


def look(shop, row, bill):
    """Read a saved bill or credit note again, in the words of the table."""
    if row["what"] == "return":                     # the rules do not say which date a credit note gets
        note = shop.send("GET", f"/api/credit-notes/{bill['id']}")
        day, tax = row["date"], note["items"][0]["tax_amount"]
        return {"date": day, "amount": note["taxable_amount"], "rate": note["items"][0]["gst_rate"], "tax": tax}
    bill = shop.saved(bill)
    day, tax = bill["invoice_date"][:10], bill["total_tax_amount"]
    return {"date": day, "amount": bill["taxable_amount"], "rate": bill["items"][0]["gst_rate"], "tax": tax}


def play(shop):
    """Play the whole table. Each bill is read at its last moment: just before its next edit, or at the end."""
    products, bills, last = {}, {}, {}              # last: name of a bill -> the line that saved it last

    def read(name):
        """Keep how the app shows this bill now."""
        line = last.pop(name)
        try:
            SAVED[line] = look(shop, TABLE[line], bills[name])
        except Exception as error:                  # noqa: BLE001  whatever breaks in the app
            SAVED[line] = error

    for line, row in TABLE.items():
        shop.today(row["happens_on"])
        if row["bill"] in last:
            read(row["bill"])
        try:
            do(shop, row, products, bills)
        except Exception as error:                  # noqa: BLE001  go on with the next line
            SAVED[line] = error
            continue
        if row["bill"]:
            last[row["bill"]] = line
    for name in list(last):
        read(name)


@pytest.fixture
def bill(request, shop):
    """One line of the table, and what the app saved for it. The first test plays the whole table."""
    if not SAVED:
        play(shop)
    if isinstance(SAVED[request.param], Exception):
        raise SAVED[request.param]
    return TABLE[request.param], SAVED[request.param]


def check(bill):
    """The saved bill must have the date, amount, rate and tax of the table."""
    row, saved = bill
    assert saved == {"date": row["date"], "amount": float(row["amount"]), "rate": float(row["rate"]), "tax": float(row["tax"])}


def name(line):
    """The name of a test, such as: line 14 edit B1."""
    return f"line {line} {TABLE[line]['what']} {TABLE[line]['bill']}"


@pytest.mark.parametrize("bill", [line for line in BILLS if line not in RIGHT_BEFORE], ids=name, indirect=True)
def test_new_bill(bill):
    """The original app gets this bill wrong."""
    check(bill)


@pytest.mark.parametrize("bill", [line for line in BILLS if line in RIGHT_BEFORE], ids=name, indirect=True)
def test_old_bill(bill):
    """The original app gets this bill right, and it must stay right."""
    check(bill)
