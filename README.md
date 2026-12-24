# UAE business finance data: fees, accounts and bank codes

Published prices of business bank accounts, payment gateways and corporate cards in the UAE, plus SWIFT and IBAN bank codes. Collected by [Raqma](https://raqma.ai/en/), a UAE comparison site. Plain CSV, free to reuse.

**Snapshot: 24 December 2026.** Providers change prices without notice, so check the linked official page before you rely on a number.

## Files

| File | What is in it | Page with notes |
|---|---|---|
| [`payment-gateways.csv`](data/payment-gateways.csv) | Card rate, fixed fee, monthly fee | [Payment gateway costs](https://raqma.ai/en/data/uae-payment-gateway-costs/) |
| [`business-accounts.csv`](data/business-accounts.csv) | Monthly fee, minimum balance | [Business account costs](https://raqma.ai/en/data/uae-business-account-costs/) |
| [`account-opening-times.csv`](data/account-opening-times.csv) | How long each bank says opening takes | [Account opening times](https://raqma.ai/en/data/uae-account-approval/) |
| [`corporate-cards.csv`](data/corporate-cards.csv) | Monthly fee, fee on foreign payments | [Corporate card fees](https://raqma.ai/en/data/uae-corporate-card-fees/) |
| [`bank-swift-iban-codes.csv`](data/bank-swift-iban-codes.csv) | SWIFT (BIC) and the three-digit bank code inside a UAE IBAN | [UAE bank SWIFT codes](https://raqma.ai/en/guides/uae-bank-swift-codes/) |

## How to read it

- **An empty cell means we have no confirmed figure.** It does not mean zero or free.
- **Each row links to the provider's own page.** Providers whose price we could not confirm on their own page are left out, so this is not a full list of the market.
- **Rates are the published starting prices** for UAE cards. Foreign cards, other currencies and large volumes are priced differently.
- **VAT.** `vat_on_fee` says whether the figure includes 5% VAT. Empty means the page does not say, or we could not confirm it.
- `note` says which plan or sales band the figure belongs to. Read it before you compare rows.
- `checked_on` is the date we read the figure on the provider's page. Opening times were read on 3 December 2026 and bank codes in December 2026.
- In `business-accounts.csv`, `fee_waived_only_above_min_balance = yes` means the account is free only while you keep the minimum balance.
- Keep `iban_bank_code` as text. Spreadsheets drop the leading zero.

## Rebuild

`python3 scripts/build.py` downloads the public pages on raqma.ai and writes the files again. Python 3.9 or later, no packages needed.

## Licence and citation

[CC BY 4.0](LICENSE). You may copy, change and use the data commercially if you credit Raqma and link to the page the data came from. For example:

> Raqma, "UAE business finance data", 24 December 2026, https://raqma.ai/en/data/

Provider names and trade marks belong to their owners. Raqma may earn a commission when it introduces a reader to some providers. Rows are included by the rule above, not by payment: [how Raqma makes money](https://raqma.ai/en/how-we-make-money/).

## Changes

- **24 December 2026.** Corrected: Alaan Business Account is AED 578 a month, not AED 79, because it needs the Premium plan. Added: Foloosi, Omnispay, botim money for Business and Qashio.
- **23 December 2026.** First version.

## Corrections

Found a wrong number? Open an issue with a link to the provider's page.

This is general information, not financial advice, an offer or a recommendation. Raqma is a comparison site, not a bank or a lender.
