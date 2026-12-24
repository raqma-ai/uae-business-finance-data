#!/usr/bin/env python3
"""Rebuild data/*.csv from the public pages on raqma.ai. Standard library only.

Fee rows are limited to NOTES: figures read on the provider's own page on CHECKED or CHECKED_ON.
Re-read those pages before changing CHECKED.

    python3 scripts/build.py            # download the pages and write data/
"""
import csv, html, io, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SITE = "https://raqma.ai"
CHECKED = "2026-12-23"  # figures below were read on the provider's own page on this date, except for the rows in CHECKED_ON
CHECKED_ON = {"Alaan Business Account": "2026-12-24", "Foloosi": "2026-12-24", "botim money for Business": "2026-12-24"}
# name on raqma.ai -> (VAT on the fee, what the figure covers, official page if it differs from the one on the site)
NOTES = {
    "Stripe UAE": ("", "Domestic cards", "https://stripe.com/ae/pricing"),
    "Ziina Business": ("included", "International cards and non-AED payments cost 1.5% more", "https://ziina.com/help-center/6847430-what-are-the-fees-to-use-ziina-business"),
    "Nomod": ("excluded", "2.37% is a payment link on the Five Days payout plan; 2.77% is in person, invoice or checkout on the Next Day plan. Terminal rates are lower", ""),
    "Telr (SME plans)": ("excluded", "Small plan, AED 25,000 to 49,999 of sales a month. Other plans have other fees", ""),
    "Mamo Business (Growth)": ("", "UAE cards charged in AED. International cards: 3.4% + AED 1", "https://www.mamopay.com/pricing"),
    "Mamo Business (Premium)": ("", "UAE cards charged in AED. International cards: 3.2% + AED 0.8", "https://www.mamopay.com/pricing"),
    "PayTabs": ("", "SMB plan, from a notice to merchants moved off the Enterprise plan on 28 August 2026. USD 50 minimum in months with sales under USD 2,000", "https://support.paytabs.com/en/support/solutions/articles/60001645971-pricing-plan-update-enterprise-to-smb-migration-what-you-need-to-know"),
    "Zbooni": ("excluded", "All-in-one plan, per order", "https://www.zbooni.com/pricing/all-in-one/"),
    "CCAvenue UAE": ("excluded", "The monthly maintenance fee is payable in advance every April", ""),
    "Foloosi": ("", "Starter package, UAE cards. Gold is 2.5% + AED 0.75, VIP is 1.5% + AED 0.5; international cards are 3% on all three. There is also a one-time setup fee", "https://www.foloosi.com/pricing"),
    "Omnispay": ("excluded", "Free Starter plan, UAE cards. International cards: 2.99% + AED 1", "https://omnispay.com/pricing"),
    "botim money for Business": ("", "2.5% is for UAE cards, 2.8% for international cards", "https://www.botim.money/salary-card"),
    "Wio Business Essential": ("included", "", "https://desk.wio.io/support/solutions/articles/501000414641-wio-business-plans-fees-guide"),
    "ruya Business Current": ("", "", ""),
    "RAKBANK RAKstarter": ("included", "No fee for the first 3 months for customers new to the bank", "https://www.rakbank.ae/globalassets/rakbank/all-pdfs/001---service-and-price-guides/bilingual/010-j00183-sp-vat-businessaccountservices-rakstarter3.pdf"),
    "Alaan Business Account": ("", "AED 499 for the Alaan Premium plan plus AED 79 for the account, which is an add-on to that plan. The page offers 3 months of Premium free", "https://www.alaan.com/pricing"),
    "Mbank Business Account": ("", "Basic account", "https://www.mbank.ae/business-banking/faqs"),
    "Mashreq NeoBiz Pro": ("excluded", "", "https://www.mashreq.com/-/jssmedia/pdfs/neobiz/NEOBiz_SOC.ashx"),
    "Mashreq NeoBiz Prime": ("excluded", "AED 200 a month below the minimum balance", "https://www.mashreq.com/-/jssmedia/pdfs/neobiz/NEOBiz_SOC.ashx"),
    "Emirates NBD Business Connect": ("included", "First 30 days free", "https://www.emiratesnbd.com/-/media/enbd/files/bub/2023/emiratesnbd_bb_schedule_of_charges.pdf"),
    "FAB Business Basic": ("excluded", "AED 100 more in a month below the minimum balance", ""),
    "Zand Business": ("included", "", "https://www.zand.ae/site-assets/files/Business-Banking-Schedule-of-Charges.pdf"),
    "CBD Business Account": ("included", "Essential account. AED 367.50 a month below the minimum balance", "https://www.cbd.ae/docs/default-source/document/portal/business-accounts-soc-vat-inclusive-en-website.pdf"),
    "Pemo": ("included", "", ""),
    "Wio Business cards": ("", "Comes with a Wio Business account, which has its own monthly fee", ""),
    "Alaan": ("included", "", ""),
    "Qashio": ("", "Free Lite plan, up to 3 users and 6 cards", "https://www.qashio.com/pricing"),
    "Pluto": ("included", "Free tier, up to 5 card users", ""),
}
UNCHECKED = {"Alaan Business Account", "Pemo", "Wio Business cards"}  # monthly fee of the card or minimum balance not confirmed
OUT = Path(__file__).resolve().parent.parent / "data"


def get(path):
    req = urllib.request.Request(path if path.startswith("http") else SITE + path,
                                 headers={"User-Agent": "raqma-open-data-build"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8-sig")


def text(s):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", s)).split())


def tables(slug):
    """CSV published next to a /en/data/ page -> {table name: [row dict]}."""
    rows = list(csv.reader(io.StringIO(get(f"/en/data/uae-{slug}/raqma-uae-{slug}.csv"))))
    if rows[0][0] != "Table":
        return {"": [dict(zip(rows[0], r)) for r in rows[1:]]}
    out, head = {}, {}
    for name, *cells in rows[1:]:
        if name not in head:
            head[name] = cells[:-1] + ["Source"]
            out[name] = []
        else:
            out[name].append(dict(zip(head[name], cells)))
    return out


def product(url):
    """First official page printed on a comparison page."""
    page = get(url)
    m = re.search(r"Fact sources:(.*?)</p>", page, re.S)
    links = re.findall(r'href="(https?://[^"]+)"', m[1]) if m else []
    return html.unescape(links[0]) if links else ""


def checked(name, fallback):
    vat, note, page = NOTES[name]
    return {"vat_on_fee": vat, "note": note, "checked_on": CHECKED_ON.get(name, CHECKED), "official_source": page or fallback}


def val(v, none=""):
    """Unknown stays an empty cell; it is never written as zero."""
    v = (v or "").strip()
    return "" if v.lower() == "not confirmed" else none if v.lower() == "none" and none else v


def money(v):
    m = re.fullmatch(r"(?:AED )?([\d,]+(?:\.\d+)?)(?: \(free\))?", v)
    return m[1].replace(",", "") if m else ""


def write(name, cols, rows):
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{name}: {len(rows)} rows")


def main():
    OUT.mkdir(exist_ok=True)
    gw = tables("payment-gateway-costs")["Published terms"]
    fz = tables("free-zone-bank-acceptance")[""]
    cards = tables("corporate-card-fees")[""]
    opening = next(v for k, v in tables("account-approval").items() if k.startswith("Business account opening time"))
    urls = sorted({r["Source"] for r in gw + fz})
    with ThreadPoolExecutor(6) as ex:
        info = dict(zip(urls, ex.map(product, urls)))

    write("payment-gateways.csv",
          ["gateway", "card_rate", "fixed_fee_aed", "monthly_fee_aed", "vat_on_fee", "note", "checked_on", "official_source", "raqma_page"],
          [{"gateway": r["Gateway"], "card_rate": val(r["Card rate"]), "fixed_fee_aed": money(val(r["Fixed fee"], "0")),
            "monthly_fee_aed": money(val(r["Monthly fee"], "0")),
            **checked(r["Gateway"], info[r["Source"]]), "raqma_page": r["Source"]} for r in gw
           if r["Gateway"] in NOTES])

    def fee(v):
        return "0" if v.startswith("AED 0 only above") else money(v)
    write("business-accounts.csv",
          ["account", "monthly_fee_aed", "min_balance_aed", "fee_waived_only_above_min_balance", "vat_on_fee", "note", "checked_on", "official_source", "raqma_page"],
          [{"account": r["Account"], "monthly_fee_aed": fee(val(r["Monthly fee"])), "min_balance_aed": "" if r["Account"] in UNCHECKED else money(val(r["Min balance"])),
            "fee_waived_only_above_min_balance": "yes" if r["Monthly fee"].startswith("AED 0 only above") else "no",
            **checked(r["Account"], info[r["Source"]]), "raqma_page": r["Source"]} for r in fz
           if r["Account"] in NOTES])

    write("account-opening-times.csv", ["bank", "stated_opening_time", "branch_visit", "official_source"],
          [{"bank": r["Bank"], "stated_opening_time": r["Stated opening time"], "branch_visit": r["Branch visit"],
            "official_source": r["Source"]} for r in opening])

    write("corporate-cards.csv",
          ["card", "monthly_fee_aed", "international_fee", "vat_on_fee", "note", "checked_on", "official_source"],
          [{"card": r["Card"], "monthly_fee_aed": "" if r["Card"] in UNCHECKED else money(val(r["Monthly fee"], "0")),
            "international_fee": val(r["International fee"]).replace(" incl. VAT", ""), **checked(r["Card"], r["Source"])} for r in cards
           if r["Card"] in NOTES])

    banks = []
    for t in re.findall(r"<table.*?</table>", get("/en/guides/uae-bank-swift-codes/"), re.S):
        cap = re.search(r"<caption>SWIFT codes: (.*?) \(", t)
        if not cap:
            continue
        for tr in re.findall(r"<tr>\s*<th scope=\"row\">.*?</tr>", t, re.S):
            th, *td = re.findall(r"<t[hd]\b.*?</t[hd]>", tr, re.S)
            src = re.search(r'href="([^"]+)"', th)
            banks.append({"bank": text(re.sub(r'<span class="footnote">.*?</span>', "", th, flags=re.S)), "group": text(cap[1]),
                          "swift_bic": text(td[0]), "iban_bank_code": text(td[1]).strip("—"), "source": html.unescape(src[1]) if src else ""})
    write("bank-swift-iban-codes.csv", ["bank", "group", "swift_bic", "iban_bank_code", "source"], banks)


if __name__ == "__main__":
    sys.exit(main())
