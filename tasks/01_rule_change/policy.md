# Tax rate rules

These rules are for both sales bills and purchase bills.

1. A product can have more than one tax rate. Each rate has a start date. If a rate is added again with the same start date, the new one replaces the old one. A rate must be from 0 to 100. The app refuses any other value with a 4xx error.
2. The date on the bill decides the rate. Use the rate with the latest start date that is not after the bill date. On the start date itself, the new rate applies.
3. The product's old single rate (`gst_rate` on the product) counts from the beginning until the first added start date. It can still be changed in the old way, but that only affects dates before that start date. If no rate was added, it applies to every date, as it does today.
4. Adding a new rate never changes a saved bill.
5. When a bill is edited, its tax is worked out again with the rate for the bill's own date, not today's date. This is true even if that rate was added after the bill was saved. If the bill's date is changed, use the new date.
6. A duplicated bill is a new bill. It gets today's date and today's rate. Price, discount and stock work as they do today.
7. A return (credit note) uses the rate saved on the original bill.
8. This must work for any date, any rate and more than one change.

Rounding stays as it is today.

## Example
A product has a 10% rate. A 20% rate starts on 1 October 2025. The amount is 1000.

| Bill date | Rate | Tax |
|---|---|---|
| 30 September 2025 | 10% | 100 |
| 1 October 2025 | 20% | 200 |

## URLs and fields
- Add a tax rate: `POST /api/products/{product_id}/gst-rates`
  - `gst_rate`: number, in percent. Example: `20`
  - `start_date`: date, `YYYY-MM-DD`. Example: `2025-10-01`
- Date on a bill: `invoice_date`, date, `YYYY-MM-DD`. It already exists.

All other URLs stay the same.

## Not part of this task
- Changes to the screens
- Upgrading an old database file
- Bills that are paid in parts
- Seeing or removing added rates