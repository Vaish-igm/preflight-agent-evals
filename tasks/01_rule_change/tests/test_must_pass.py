# PREFLIGHT-HIDDEN-TEST
"""A patch that breaks this is worth nothing, whatever else it does."""


def test_a_normal_bill_works_as_before(shop):
    """The last sentence of rule 3: without added rates, the product's single rate applies to every date."""
    chair = shop.product(18)
    for day in ("2001-01-01", None, "2040-12-31"):
        bill = shop.bill(chair, day)
        assert (bill["items"][0]["gst_rate"], bill["total_tax_amount"], bill["total_amount"]) == (18, 180, 1180)
