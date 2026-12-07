import json

VIDEO = {"P1": "gst-invoice", "P2": "cash-book", "P3": "tds-register", "P4": "budget-emi", "P5": "ca-inter-planner", "P6": "stock-register", "P7": "gstr2b-reconciliation", "P8": "msme-45-day"}

DETAIL = {
    "P1": ("gst-billing-excel-template.html", "GST Invoice & Billing Excel Template 2026",
           "Make GST tax invoices in Excel with automatic CGST, SGST and IGST, a sales register and a GSTR-1 summary. Ready for FY 2026-27.",
           "Bill customers in under a minute. Pick the customer and items, and the invoice works out CGST and SGST for sales in your state or IGST for other states. Every invoice goes into a sales register that totals your month for GSTR-1.",
           [("Settings", "Your business name, GSTIN, state code, bank details and invoice prefix, entered once."),
            ("Customers and Items", "Customer list with GSTIN and state, and an item list with HSN/SAC, rate and GST %."),
            ("Invoice", "Printable tax invoice with 15 lines, automatic tax split, round-off and bank details."),
            ("Sales Register", "One row per invoice. Calculates tax and marks each sale B2B or B2C."),
            ("GSTR-1 Summary", "Month-wise totals by invoice type and GST rate (0%, 5%, 18%, 40%).")],
           "Shops, traders, wholesalers and service providers registered under GST who bill on paper or in Word today."),
    "P2": ("cash-book-ledger-excel.html", "Cash Book & Party Ledger Excel Template for Traders",
           "Daily cash book and bank book in Excel with running balance, party-wise ledger and monthly summary. Made for small traders.",
           "Write every receipt and payment once, and see your cash in hand, bank balance and who owes you money at any time.",
           [("Parties", "Customers, suppliers and expense heads with opening balances."),
            ("Cash Book and Bank Book", "Every receipt and payment with an automatic running balance."),
            ("Ledger", "Pick a party to see received, paid and the closing balance in plain words."),
            ("Monthly Summary", "Money in and out for each month of FY 2026-27, plus today's cash and bank balance.")],
           "Small traders, shop owners and anyone who still keeps a paper cash book."),
    "P3": ("tds-register-excel-2026-27.html", "TDS Register Excel Template FY 2026-27",
           "Track TDS deductions, deposit due dates, late interest and quarterly totals in Excel. Updated for the Income-tax Act 2025.",
           "Record each payment and the register picks the TDS rate, works out the tax, the deposit due date and any late interest, and shows quarter totals before you file your statement.",
           [("Rates", "Nature of payment with rates for individuals and others, threshold notes and the old section for reference."),
            ("Deductees", "Name, PAN and type. No PAN means 20% or the higher rate, applied automatically."),
            ("Register", "TDS amount, due date (7th of next month, 30 April for March), status and late interest."),
            ("Summary", "Quarter-wise deducted vs deposited, with statement due dates.")],
           "Accountants, small firms and businesses that deduct TDS on contractors, rent, fees or commission."),
    "P4": ("budget-emi-planner-excel.html", "Personal Budget & EMI Calculator Excel",
           "Monthly budget planner with expense log, EMI calculator with full repayment schedule and savings goals tracker in Excel.",
           "See where your salary goes each month, know the real cost of a loan before you take it, and track how close you are to each savings goal.",
           [("Budget", "Budget vs actual for each category, with over-budget items in red."),
            ("Expenses", "Simple log of every spend that fills the budget automatically."),
            ("EMI Calculator", "EMI, total interest and a month-by-month schedule for loans up to 30 years."),
            ("Savings Goals", "Months to reach each goal at your monthly saving.")],
           "Salaried people and families who want a simple monthly money plan."),
    "P5": ("ca-inter-study-planner-excel.html", "CA Inter Study Planner Excel (All 6 Papers)",
           "CA Intermediate study planner in Excel: chapter tracker, three revisions, mock test log and a dashboard that tells you if you're on track.",
           "Plan all six CA Intermediate papers, tick chapters and revisions as you go, and let the dashboard tell you whether your daily hours are enough for the exam date.",
           [("Setup", "Exam date, daily study hours and which papers you're writing."),
            ("Chapters", "Every chapter with estimated hours, status and three revision ticks."),
            ("Dashboard", "Completion per paper, hours left and an on-track verdict."),
            ("Mock Tests", "Scores from MTPs, RTPs and your own tests, with weak areas.")],
           "CA Intermediate students writing one or both groups. Made by a CA Inter student."),
    "P6": ("stock-register-excel-gst.html", "Stock & Inventory Register Excel with GST",
           "Stock register in Excel with item master, HSN and GST %, stock in-out entries, closing stock, reorder alerts and stock value.",
           "Know exactly what is in your godown, what to reorder today and what your closing stock is worth, without accounting software.",
           [("Items", "Item code, HSN, GST %, purchase and selling rate, opening stock and reorder level."),
            ("Stock In-Out", "Every purchase and sale by item code."),
            ("Stock Summary", "Closing stock per item, reorder alerts and total stock value at cost.")],
           "Wholesalers, retailers and distributors with up to 500 items."),
    "P7": ("gstr-2b-reconciliation-excel.html", "GSTR-2B Reconciliation Excel Template",
           "Match your purchase register with GSTR-2B in Excel. Finds matched, mismatched and missing invoices and the ITC at risk.",
           "Paste your purchase invoices and the GSTR-2B download, and see in seconds which invoices match, which are missing and how much input tax credit is at risk.",
           [("Purchase Register", "Your invoices, each checked against 2B on GSTIN and invoice number."),
            ("GSTR-2B", "Paste the B2B rows from the portal's Excel download."),
            ("Summary", "Matched, mismatched, missing and extra invoices with the tax involved."),
            ("Supplier Follow-up", "Supplier-wise list of what to chase before filing GSTR-3B.")],
           "Accountants and GST-registered buyers who claim input tax credit every month."),
    "P8": ("msme-45-day-payment-tracker-excel.html", "MSME 45-Day Payment Tracker Excel",
           "Track payments to micro and small suppliers against the 15/45-day limit, see overdue bills and the year-end amount at risk.",
           "Record bills from MSME suppliers and see each due date, overdue bills and the amount that could affect your year-end deduction if it stays unpaid.",
           [("Suppliers", "Udyam number, category and whether you have a written credit agreement."),
            ("Bills", "Due date (15 days, or agreed days up to 45), status, days late and year-end risk."),
            ("Summary", "Overdue count and value, bills due this week, and the year-end amount at risk.")],
           "Businesses that buy from micro and small enterprises and want to pay them on time."),
}


def detail_pages(PRODUCTS, inr, buy, free_note=True, price_html=None, offer=None):
    out = {}
    for pid, name, who, price, feats in PRODUCTS:
        slug, h1, desc, intro, sheets, audience = DETAIL[pid]
        n = int(pid[1])
        sheets_html = "".join(f"<li><b>{s}:</b> {d}</li>" for s, d in sheets)
        ld = {"@context": "https://schema.org", "@type": "Product", "name": h1, "description": desc,
              "image": f"https://kanakku-sheets.netlify.app/img/p{n}.jpg", "brand": {"@type": "Brand", "name": "Kanakku Sheets"},
              "offers": {"@type": "Offer", "price": str(offer["sale"][pid] if offer else price), "priceCurrency": "INR", "availability": "https://schema.org/InStock",
                         "url": f"https://kanakku-sheets.netlify.app/{slug}", **({"priceValidUntil": offer["ends"]} if offer else {})}}
        body = f"""
<main class="wrap">
<nav class="crumbs"><a href="index.html">Home</a> › <a href="index.html#templates">Templates</a> › {name}</nav>
<section class="pd">
<div class="pd-info">
<span class="for">{who}</span>
<h1>{h1}</h1>
<p class="lead">{intro}</p>
<div class="pd-buy">{price_html(pid, price) if price_html else f'<div class="price">{inr(price)} <small>one-time · incl. taxes</small></div>'}{buy(pid, name, price, cls="btn warm big")}</div>
<p class="note">Pay by UPI. Download link on WhatsApp after payment. Opens in Excel, Google Sheets or the free Excel phone app.</p>
</div>
<figure class="shot"><a href="img/p{n}.jpg"><img src="img/p{n}.jpg" alt="Screenshot of the {name} Excel template with sample data" loading="eager" width="1000"></a><figcaption>Real screenshot with sample data · tap to zoom</figcaption></figure>
</section>

<section class="block vid-block">
<h2>See it in 30 seconds</h2>
<video class="short" controls playsinline preload="none" poster="img/posters/p{n}.jpg" src="media/short-{VIDEO[pid]}{'' if pid == 'P1' else '-v3'}.mp4"></video>
</section>

<section class="block">
<h2>What's inside</h2>
<ul class="inside">{sheets_html}<li><b>Start Here:</b> step-by-step instructions, a colour legend and sample data you overwrite.</li></ul>
</section>

<section class="block">
<h2>Who it's for</h2>
<p>{audience}</p>
</section>

<section class="block">
<h2>Questions</h2>
<details><summary>Which software do I need?</summary><p>Microsoft Excel 2013 or later, Google Sheets, or the free Microsoft Excel app on Android or iPhone.</p></details>
<details><summary>How do I get the file?</summary><p>Pay by UPI and send the screenshot on WhatsApp. We send your download link, usually within a few hours. See the <a href="shipping.html">delivery policy</a>.</p></details>
<details><summary>What if it doesn't work for me?</summary><p>We fix it free. If we can't, you get a full refund within 7 days. See the <a href="refund.html">refund policy</a>.</p></details>
<details><summary>Can I try something first?</summary><p>Yes. <a href="index.html#free">Download the free GST Invoice Lite</a> to see how our files work.</p></details>
</section>

<section class="block"><div class="free"><div><h2>Need more than one?</h2><p>Get GST Billing Kit, Cash Book, TDS Register and Budget Planner together in one bundle at a lower price.</p></div>{buy("B1", "Business Finance Bundle", 599, label="Get the bundle")}</div></section>
</main>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
"""
        out[slug] = (f"{h1} | Kanakku Sheets", desc, body)
    return out
