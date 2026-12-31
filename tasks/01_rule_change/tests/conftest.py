# PREFLIGHT-HIDDEN-TEST
"""A clock that stands still, and a shop that works only through the app's URLs."""
import pytest
from freezegun import freeze_time

clock = freeze_time("2026-03-20 12:00").start()     # before the app is loaded, so that all of its code sees this clock
from tests.conftest import client, setup_db         # noqa: E402,F401  the app's own setup: an empty database and an admin


class Shop:
    """A shop with one customer. Each method does one thing through a URL, and the app must accept it."""

    def __init__(self, client):
        """Open the shop on 20 March 2026."""
        self.client = client
        self.today("2026-03-20")
        # without a financial year, the original app gives two credit notes in a row the same number and crashes
        year = self.send("POST", "/api/financial-years/", label="all", start_date="2000-01-01", end_date="2050-12-31")
        self.send("PUT", f"/api/financial-years/{year['id']}/activate")
        self.customer = self.send("POST", "/api/ledgers/", name="Asha", address="Pune", phone_number="9999999999")["id"]

    def today(self, day):
        """Move the clock to noon on this day."""
        clock.move_to(f"{day} 12:00")

    def send(self, method, url, **fields):
        """Send one request and return the answer."""
        answer = self.client.request(method, url, json=fields or None)
        assert answer.status_code < 300, f"{method} {url}: {answer.status_code} {answer.text[:200]}"
        return answer.json()

    def product(self, rate, sku="chair"):
        """Add a product with its old single rate. Returns its id."""
        return self.send("POST", "/api/products/", sku=sku, name=sku, price=1000, gst_rate=rate, initial_quantity=10**6)["id"]

    def change_product(self, product, rate, sku="chair", price=1000):
        """Change the product's old single rate, or its price, in the old way."""
        self.send("PUT", f"/api/products/{product}", sku=sku, name=sku, price=price, gst_rate=rate)

    def add_rate(self, product, rate, start):
        """Add a tax rate with a start date."""
        self.send("POST", f"/api/products/{product}/gst-rates", gst_rate=rate, start_date=start)

    def fields(self, product, day, amount, **more):
        """The fields of a bill with one line. With day=None the app decides the date."""
        line = {"product_id": product, "quantity": 1, "unit_price": amount}
        return {"ledger_id": self.customer, "invoice_date": day, "items": [line]} | more

    def bill(self, product, day, amount=1000, **more):
        """Make a new bill."""
        return self.saved(self.send("POST", "/api/invoices/", **self.fields(product, day, amount, **more)))

    def edit(self, bill, product, day, amount=1000, **more):
        """Save an old bill again with these fields."""
        return self.saved(self.send("PUT", f"/api/invoices/{bill['id']}", **self.fields(product, day, amount, **more)))

    def duplicate(self, bill):
        """Copy a bill. Returns the new one."""
        return self.saved(self.send("POST", f"/api/invoices/{bill['id']}/duplicate"))

    def give_back(self, bill):
        """The customer returns everything on a bill with one line. Returns the credit note."""
        line = {"invoice_id": bill["id"], "invoice_item_id": bill["items"][0]["id"], "quantity": 1}
        return self.send("POST", "/api/credit-notes/", ledger_id=self.customer, invoice_ids=[bill["id"]], items=[line])

    def saved(self, bill):
        """Read a bill again, as the app saved it."""
        return self.send("GET", f"/api/invoices/{bill['id']}")

    def stock(self):
        """How much of the only product is left."""
        return self.send("GET", "/api/products/with-inventory")["items"][0]["current_stock"]


@pytest.fixture
def shop(client):
    """A new shop for each test."""
    return Shop(client)
