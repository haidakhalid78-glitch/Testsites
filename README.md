# Testsites — Public website readability and price-signal checker

This repository contains a manual research script that checks a small list of car-rental websites for:
- HTTP response status;
- robots.txt permission for the configured research user agent;
- visible vehicle-model keywords;
- visible price-like strings and short surrounding excerpts.

It writes Markdown reports under `report/`.

## Run

```bash
python -m pip install requests
python check_sites.py
```

Or use Actions → check-sites → Run workflow. The workflow is manual-only.

## Important limits

- A readable price string is not a verified quote. It may be stale, promotional, unrelated to the model, or missing taxes/insurance/deposit.
- The script does not prove that scraping is permitted by a site's terms of service. Review each site's terms and robots.txt before collecting or reusing data.
- It does not access JavaScript-rendered content, book vehicles, or verify availability.
- Results must be checked with the rental provider before being shared with customers.

## Monetization path

A potential B2B service is a manually verified competitor-price snapshot for local rental agencies. Use only permitted sources, cite each source and timestamp, and sell analysis rather than republishing another company's content. A customer, payment method, and service agreement are not configured here.
