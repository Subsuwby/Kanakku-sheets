import os
from site_cfg import BASE
from detail import DETAIL, detail_pages

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.dirname(os.path.abspath(__file__))
UPDATED = "6 December 2026"
NAME = "S Sumanth"
ADDR = "No. 78, Narayana Mudali Street, Sowcarpet, Chennai, Tamil Nadu 600001, India"
EMAIL = "s98670933@gmail.com"
PHONE = "+91 98409 33403"

PRODUCTS = [
    ("P1", "GST Billing Kit 2026", "Traders and shops", 299, ["GST invoices with auto CGST/SGST/IGST split", "Customer and item masters", "Monthly sales register for GSTR-1"]),
    ("P2", "Trader Cash Book & Ledger", "Small traders", 249, ["Daily cash and bank book", "Party-wise ledgers with running balance", "Month-end summary"]),
    ("P3", "TDS Register FY 2026-27", "Accountants and small firms", 199, ["Deduction register under the Income-tax Act 2025 sections", "Due-date tracker for deposits and quarterly statements", "Deductee-wise summary"]),
    ("P4", "Personal Budget & EMI Planner", "Salaried people", 149, ["Monthly budget against actuals", "EMI and loan schedule calculator", "Savings goal tracker"]),
    ("P5", "CA Inter Study Planner", "CA students", 99, ["Subject and chapter-wise plan", "Revision cycles and mock-test log", "Progress dashboard"]),
    ("P6", "Stock & Inventory Register (GST)", "Wholesalers and retailers", 249, ["Item-wise inward and outward register", "Closing stock with reorder alerts", "HSN and GST rate columns"]),
    ("P7", "GSTR-2B Reconciliation", "Accountants and GST buyers", 299, ["Match purchase register with GSTR-2B", "Flags missing and mismatched invoices", "Supplier-wise follow-up list"]),
    ("P8", "MSME 45-Day Payment Tracker", "Businesses buying from MSME suppliers", 199, ["Tracks due dates on MSME supplier bills", "Highlights bills past 45 days", "Year-end summary for review"]),
]
BUNDLE = ("B1", "Business Finance Bundle", "GST Billing Kit + Cash Book & Ledger + TDS Register + Budget & EMI Planner", 599, 896)


OFFER = {
    "ends": "2026-12-31", "ends_label": "31 Dec", "first": 25,
    "sale": {"P1": 239, "P2": 199, "P3": 159, "P4": 119, "P5": 79, "P6": 199, "P7": 239, "P8": 159, "B1": 479},
    "early": {"P1": 139, "P2": 99, "P6": 99, "P7": 139, "B1": 379},
}


def inr(n):
    return f"₹{n:,}"


def now_price(pid, base):
    if not OFFER:
        return base
    return OFFER["early"].get(pid, OFFER["sale"].get(pid, base))


def price_html(pid, base, small="one-time · incl. taxes"):
    if not OFFER or pid not in OFFER["sale"]:
        return f'<div class="price">{inr(base)} <small>{small}</small></div>'
    sale, early = OFFER["sale"][pid], OFFER["early"].get(pid)
    tag = f'First {OFFER["first"]} buyers · then {inr(sale)} till {OFFER["ends_label"]}' if early else f'Launch offer: 20% off till {OFFER["ends_label"]}'
    return (f'<div class="price" data-pp="{pid}" data-base="{base}" data-sale="{sale}" data-early="{early or ""}" data-small="{small}">'
            f'{inr(now_price(pid, base))} <s class="was">{inr(base)}</s> <span class="otag">{tag}</span><small>{small}</small></div>')


OFFER_BAR = (f'<div class="offer-bar" id="offerBar"><b>Launch offer</b> 20% off all templates till {OFFER["ends_label"]}'
             f'<span id="offerEarly"> · Extra ₹100 off for the first {OFFER["first"]} buyers (templates ₹199+): <b id="offerLeft">{OFFER["first"]}</b> left</span></div>') if OFFER else ""
OFFER_NOTE = (f' Launch offer prices are valid till {OFFER["ends_label"]} 2026. The extra ₹100 off applies to the first {OFFER["first"]} orders, on templates priced ₹199 or more after the 20% discount.') if OFFER else ""


def page(title, desc, body, fn=""):
    TPL_LINKS = "".join(f'<li><a href="{v[0]}">{v[1].split(" Excel")[0].replace(" Template","")}</a></li>' for v in DETAIL.values())
    nav = [("index.html#templates", "Templates"), ("guides.html", "Guides"), ("about.html", "About"), ("contact.html", "Contact")]
    nav_html = "".join(f'<a href="{h}">{t}</a>' for h, t in nav)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{BASE}/{fn}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:url" content="{BASE}/{fn}">
<meta name="theme-color" content="#0F4A37">
<meta name="google-site-verification" content="VyTBWdYrG0YWo4KMHCA8qRo0Wnt52155ubO1iBd_K5U" />
<meta name="google-site-verification" content="1lYSpRWSPun77ElB4LQMgVEnWXjw2ZNP0IqLtXVt9nQ" />
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@500;600;700&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@500&display=swap">
<link rel="stylesheet" href="style.css">
</head>
<body>
{OFFER_BAR}<header class="top"><div class="wrap"><a class="logo" href="index.html">Kanakku <span>Sheets</span></a><nav class="main">{nav_html}</nav></div></header>
{body}
<footer><div class="wrap">
<div class="cols">
<div><h4>Kanakku Sheets</h4><p>Ready-to-use Excel templates for GST, accounts, TDS and personal finance. Made in Chennai.</p></div>
<div><h4>Templates</h4><ul>{TPL_LINKS}<li><a href="index.html#free">Free GST Invoice Lite</a></li></ul></div>
<div><h4>Policies</h4><ul><li><a href="terms.html">Terms and Conditions</a></li><li><a href="privacy.html">Privacy Policy</a></li><li><a href="refund.html">Cancellation and Refund Policy</a></li><li><a href="shipping.html">Shipping and Delivery Policy</a></li></ul></div>
<div><h4>Contact</h4><ul><li><a href="contact.html">Contact us</a></li><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li><a href="tel:+919840933403">{PHONE}</a></li></ul></div>
</div>
<p class="legal">© 2026 Kanakku Sheets, owned and operated by {NAME}, {ADDR}.</p>
</div></footer>
<a class="wa" id="waFloat" href="#">WhatsApp us</a>
<dialog id="payDlg" class="pay">
<button class="x" id="payClose" type="button" aria-label="Close">×</button>
<p class="eyebrow">Pay by UPI</p>
<h3 id="payName"></h3>
<div class="amt" id="payAmt"></div>
<ol>
<li><a class="btn" id="payUpi" href="#">Pay with GPay / PhonePe / Paytm</a><span class="note">Or pay to UPI ID <b id="payId"></b> <button class="btn ghost sm" id="payCopy" type="button">Copy UPI ID</button></span></li>
<li><a class="btn warm" id="payWa" href="#" target="_blank" rel="noopener">Send screenshot on WhatsApp</a><span class="note">Your download link comes on WhatsApp within a few hours (10 am – 10 pm).</span></li>
</ol>
</dialog>
<script src="links.js"></script>
<script>
(function(){{
  var K = window.KS || {{}}, wa = function(msg){{ return "https://wa.me/" + K.whatsapp + "?text=" + encodeURIComponent(msg); }};
  document.getElementById("waFloat").href = wa("Hi, I have a question about Kanakku Sheets.");
  var O = K.offer || {{}}, live = O.ends && Date.now() <= new Date(O.ends).getTime(), left = live ? Math.max(0, O.left || 0) : 0;
  var rs = function(n){{ return "₹" + Number(n).toLocaleString("en-IN"); }}, bar = document.getElementById("offerBar");
  if (bar) {{ if (!live) bar.remove(); else if (!left) document.getElementById("offerEarly").remove(); else document.getElementById("offerLeft").textContent = left; }}
  var pick = function(d){{ return !live ? d.base : (left && d.early ? d.early : d.sale); }};
  document.querySelectorAll("[data-pp]").forEach(function(el){{
    var d = el.dataset, p = pick(d);
    var tag = !live ? "" : (left && d.early ? "First " + left + " buyers · then " + rs(d.sale) + " till 31 Dec" : "Launch offer: 20% off till 31 Dec");
    el.innerHTML = rs(p) + (live ? ' <s class="was">' + rs(d.base) + '</s> <span class="otag">' + tag + '</span>' : "") + " <small>" + d.small + "</small>";
  }});
  document.querySelectorAll("[data-buy]").forEach(function(a){{
    if (!a.dataset.base) return; var p = pick(a.dataset);
    a.dataset.price = p; a.textContent = a.dataset.label + " · " + rs(p);
  }});
  document.querySelectorAll("[data-tp]").forEach(function(td){{
    if (!live) td.innerHTML = rs(td.dataset.base);
  }});
  document.querySelectorAll("[data-buy]").forEach(function(a){{
    var id = a.dataset.buy, link = (K.pay || {{}})[id];
    if (link) {{ a.href = link; a.target = "_blank"; a.rel = "noopener"; }}
    else {{ a.href = "#"; a.addEventListener("click", function(e){{ e.preventDefault(); openPay(a.dataset.name, a.dataset.price); }}); }}
  }});
  var dlg = document.getElementById("payDlg");
  function openPay(name, price){{
    var upi = "upi://pay?pa=" + encodeURIComponent(K.upi) + "&pn=" + encodeURIComponent("Kanakku Sheets") + "&am=" + price + ".00&cu=INR&tn=" + encodeURIComponent(name);
    document.getElementById("payName").textContent = name;
    document.getElementById("payAmt").textContent = "₹" + Number(price).toLocaleString("en-IN");
    document.getElementById("payUpi").href = upi;
    document.getElementById("payId").textContent = K.upi;
    document.getElementById("payWa").href = wa("Hi, I paid ₹" + price + " by UPI for " + name + ". Payment screenshot attached. My email: ");
    document.getElementById("payCopy").textContent = "Copy UPI ID";
    dlg.showModal();
  }}
  document.getElementById("payCopy").addEventListener("click", function(){{
    var b = this; navigator.clipboard.writeText(K.upi).then(function(){{ b.textContent = "Copied"; }}, function(){{ b.textContent = K.upi; }});
  }});
  document.getElementById("payClose").addEventListener("click", function(){{ dlg.close(); }});
  dlg.addEventListener("click", function(e){{ if (e.target === dlg) dlg.close(); }});
  document.querySelectorAll("[data-free]").forEach(function(a){{
    a.href = K.free ? K.free : wa("Hi, please send me the free GST Invoice Lite template.");
    a.target = "_blank"; a.rel = "noopener";
  }});
}})();
</script>
</body>
</html>
"""


def buy(pid, name, price, label="Buy now", cls="btn"):
    p = now_price(pid, price)
    o = f' data-base="{price}" data-sale="{OFFER["sale"][pid]}" data-early="{OFFER["early"].get(pid, "")}"' if OFFER and pid in OFFER["sale"] else ""
    return f'<a class="{cls}" href="contact.html" data-buy="{pid}" data-name="{name}" data-price="{p}" data-label="{label}"{o}>{label} · {inr(p)}</a>'


ICONS = {"P1": "GST", "P2": "₹", "P3": "TDS", "P4": "EMI", "P5": "CA", "P6": "STK", "P7": "2B", "P8": "45"}
cards = []
for pid, name, who, price, feats in PRODUCTS:
    li = "".join(f"<li>{f}</li>" for f in feats)
    slug = DETAIL[pid][0]
    cards.append(f'<article class="card"><a class="thumb" href="{slug}"><img src="img/p{pid[1]}.jpg" alt="{name} Excel template screenshot" loading="lazy"></a><div class="card-top"><span class="ico">{ICONS[pid]}</span><span class="for">{who}</span></div><h3><a href="{slug}">{name}</a></h3><ul>{li}</ul>{price_html(pid, price)}<div class="card-actions"><a class="more" href="{slug}">See details</a>{buy(pid, name, price)}</div></article>')
bid, bname, bwho, bprice, bworth = BUNDLE
cards.insert(0, f'<article class="card feature"><div class="card-top"><span class="ico">4in1</span><span class="badge">Best value · 4 in 1</span></div><h3>{bname}</h3><p class="bundle-desc">{bwho}.</p>{price_html(bid, bprice, f"4 templates worth {inr(bworth)}")}{buy(bid, bname, bprice, cls="btn warm")}</article>')


def tbl_price(pid, base):
    if not OFFER:
        return inr(base)
    return f"<span data-tp data-base='{base}'><s>{inr(base)}</s> {inr(OFFER['sale'][pid])}</span>"


rows = "".join(f"<tr><td>{n}</td><td>{w}</td><td class='r'>{tbl_price(i, p)}</td></tr>" for i, n, w, p, _ in PRODUCTS)
rows += f"<tr><td><b>{bname}</b></td><td>4 templates</td><td class='r'><b>{tbl_price(bid, bprice)}</b></td></tr>"
rows += "<tr><td>GST Invoice Lite</td><td>Anyone</td><td class='r'>Free</td></tr>"

index_body = f"""
<main class="wrap">
<section class="hero">
<div class="hero-text">
<div class="ta">Ready-made Excel templates</div>
<h1>GST, accounts and TDS sorted <span>in minutes</span>, not hours</h1>
<p>Workbooks for traders, accountants, salaried people and CA students. Every file has sample data and a Start Here sheet, and opens in Excel, Google Sheets or the free Excel phone app.</p>
<div class="btn-row"><a class="btn" href="#templates">See templates</a><a class="btn ghost" href="#free">Get the free one</a></div>
</div>
<div class="hero-art" aria-hidden="true">
<div class="sheet">
<div class="sheet-bar"><i></i><i></i><i></i><b>GST_Billing_Kit.xlsx</b></div>
<div class="sheet-row head"><span>Item</span><span>Taxable</span><span>GST</span></div>
<div class="sheet-row"><span>PVC pipe</span><span>₹3,600</span><span>₹648</span></div>
<div class="sheet-row"><span>Copper wire</span><span>₹2,900</span><span>₹522</span></div>
<div class="sheet-row"><span>Switch board</span><span>₹950</span><span>₹171</span></div>
<div class="sheet-row total"><span>Invoice total</span><span></span><span>₹8,791</span></div>
</div>
<div class="chip c1">CGST + SGST split ✓</div>
<div class="chip c2">GSTR-1 ready ✓</div>
</div>
</section>
<section class="trust">
<div><b>8</b><span>ready templates</span></div>
<div><b>FY 26-27</b><span>updated rates</span></div>
<div><b>UPI</b><span>pay in seconds</span></div>
<div><b>WhatsApp</b><span>quick support</span></div>
</section>

<section class="block" id="templates">
<div class="sec-head"><h2>Templates</h2><p>Pick one, or save with the bundle.</p></div>
<div class="grid">{''.join(cards)}</div>
</section>

<section class="block" id="free">
<div class="free"><div><h2>Free: GST Invoice Lite</h2><p>A simple GST invoice that splits CGST, SGST and IGST for you. Try it before you buy anything.</p></div><a class="btn" href="contact.html" data-free>Get it free</a></div>
</section>

<section class="block">
<h2>How buying works</h2>
<div class="steps">
<div><b>Pay securely</b><br>Pay by UPI from GPay, PhonePe, Paytm or any UPI app.</div>
<div><b>Get your download link</b><br>Send your payment screenshot on WhatsApp and get your download link, usually within a few hours.</div>
<div><b>Open and start</b><br>Open the .xlsx file, read the Start Here sheet, and replace the sample data with yours.</div>
</div>
</section>

<section class="block" id="pricing">
<h2>Pricing</h2>
<p style="color:var(--muted);margin-top:0">All prices are in Indian Rupees and include applicable taxes. One-time payment, no subscription.{OFFER_NOTE}</p>
<div style="overflow-x:auto"><table class="price-tbl"><thead><tr><th>Template</th><th>Made for</th><th class="r">Price</th></tr></thead><tbody>{rows}</tbody></table></div>
</section>

<section class="block">
<h2>Questions</h2>
<details><summary>Which software do I need?</summary><p>Microsoft Excel 2013 or later, Google Sheets, or the free Microsoft Excel app on Android or iPhone.</p></details>
<details><summary>How do I receive the file?</summary><p>It's a digital download, so nothing is shipped. We send your download link on WhatsApp after payment. See our <a href="shipping.html">Shipping and Delivery Policy</a>.</p></details>
<details><summary>What if the file doesn't work for me?</summary><p>Message us on WhatsApp and we'll fix it free. If we can't, you get a full refund within 7 days of purchase. See our <a href="refund.html">Cancellation and Refund Policy</a>.</p></details>
<details><summary>Do the templates file my returns?</summary><p>No. They help you keep records and prepare figures. Always verify tax figures before filing.</p></details>
</section>
</main>
"""

about_body = f"""
<main class="wrap"><article class="doc">
<h1>About us</h1>
<p>Kanakku Sheets makes ready-to-use Excel templates for everyday accounting and tax work in India.</p>
<p>The business is run by {NAME}, a B.Com graduate and CA Intermediate student based in Sowcarpet, Chennai. Working with traders and accounts every day showed that small businesses spend hours rebuilding the same spreadsheets for GST bills, cash books and TDS. Kanakku Sheets turns those into tested templates with clear instructions, sample data and support on WhatsApp.</p>
<h2>What we sell</h2>
<p>Digital Excel templates (.xlsx files), delivered as instant downloads. We don't sell physical products, and we don't offer tax filing or professional advice.</p>
<h2>Business details</h2>
<div class="contact-box">
<div><b>Business name</b>Kanakku Sheets</div>
<div><b>Owner</b>{NAME} (sole proprietor)</div>
<div><b>Address</b>{ADDR}</div>
<div><b>Contact</b><a href="mailto:{EMAIL}">{EMAIL}</a><br><a href="tel:+919840933403">{PHONE}</a></div>
</div>
</article></main>
"""

contact_body = f"""
<main class="wrap"><article class="doc">
<h1>Contact us</h1>
<p>We reply within 24 hours, Monday to Saturday, 10 am to 7 pm IST. For the quickest help with a purchase, message us on WhatsApp with your Razorpay payment ID.</p>
<div class="contact-box">
<div><b>WhatsApp and phone</b><a href="tel:+919840933403">{PHONE}</a></div>
<div><b>Email</b><a href="mailto:{EMAIL}">{EMAIL}</a></div>
<div><b>Address</b>{ADDR}</div>
<div><b>Business</b>Kanakku Sheets, owned and operated by {NAME}</div>
</div>
<h2>Grievance officer</h2>
<p>{NAME}<br>Email: <a href="mailto:{EMAIL}">{EMAIL}</a> · Phone: {PHONE}<br>We acknowledge complaints within 48 hours and resolve them within 30 days.</p>
</article></main>
"""

terms_body = f"""
<main class="wrap"><article class="doc">
<h1>Terms and Conditions</h1>
<p class="upd">Last updated: {UPDATED}</p>
<p>These terms apply to your use of this website and to any purchase from Kanakku Sheets, owned and operated by {NAME}, {ADDR} ("we", "us"). By using this website or buying a template, you agree to these terms.</p>
<h2>1. Products</h2>
<p>We sell digital Excel templates (.xlsx files). Product descriptions and screenshots show what each file contains. Templates are tools for record-keeping. They are not tax, legal or accounting advice, and you're responsible for checking all figures before filing any return or making a decision.</p>
<h2>2. Prices and payment</h2>
<p>Prices are in Indian Rupees and include applicable taxes. Payments are processed by Razorpay. We don't see or store your card, UPI or bank details. We may change prices at any time, but the price shown when you pay is the price you're charged.</p>
<h2>3. Licence</h2>
<p>Each purchase gives you a personal, non-transferable licence to use the template for your own work or your own business, on any number of your devices. You may not resell, share, upload or redistribute the file or modified copies of it, in whole or in part. Firms that want to use a template across several clients or staff should contact us for a firm licence.</p>
<h2>4. Delivery</h2>
<p>Delivery is digital, as described in our <a href="shipping.html">Shipping and Delivery Policy</a>.</p>
<h2>5. Refunds</h2>
<p>Refunds are governed by our <a href="refund.html">Cancellation and Refund Policy</a>.</p>
<h2>6. Accuracy</h2>
<p>We build and test each template carefully and update rates and section references when the law changes. We don't guarantee that a template is free of errors or suits every situation. Tax rates, due dates and rules change, so verify them with official sources.</p>
<h2>7. Limitation of liability</h2>
<p>To the extent allowed by law, our total liability for any claim relating to a purchase is limited to the amount you paid for that template. We're not liable for indirect losses, penalties, interest or lost profits arising from use of a template.</p>
<h2>8. Intellectual property</h2>
<p>The templates, their design, formulas and this website's content belong to Kanakku Sheets.</p>
<h2>9. Governing law</h2>
<p>These terms are governed by the laws of India. Courts in Chennai, Tamil Nadu have exclusive jurisdiction.</p>
<h2>10. Contact</h2>
<p>Questions about these terms: <a href="mailto:{EMAIL}">{EMAIL}</a> or {PHONE}.</p>
</article></main>
"""

privacy_body = f"""
<main class="wrap"><article class="doc">
<h1>Privacy Policy</h1>
<p class="upd">Last updated: {UPDATED}</p>
<p>This policy explains what personal data Kanakku Sheets ({NAME}, {ADDR}) collects and how it's used, in line with India's Digital Personal Data Protection Act, 2023.</p>
<h2>What we collect</h2>
<ul>
<li><b>Purchase details:</b> your name, email address, phone number, the product bought, amount and payment ID, which Razorpay shares with us after you pay.</li>
<li><b>Messages:</b> anything you send us by WhatsApp or email.</li>
</ul>
<p>We don't collect or store card numbers, UPI PINs or bank login details. Razorpay handles payments under its own <a href="https://razorpay.com/privacy/" target="_blank" rel="noopener">privacy policy</a>.</p>
<h2>Why we use it</h2>
<ul>
<li>To deliver your download link and send updated versions of templates you bought.</li>
<li>To answer your support questions and process refunds.</li>
<li>To keep records required under tax and accounting law.</li>
</ul>
<p>We don't sell or rent your data, and we don't send marketing messages unless you ask for them.</p>
<h2>Who we share it with</h2>
<p>Only with service providers needed to run the store: Razorpay (payments), Google (file delivery and email), and our website host. We may disclose data if required by law.</p>
<h2>How long we keep it</h2>
<p>Purchase records are kept for 8 years as required for accounting records. Support messages are deleted within 2 years.</p>
<h2>Your rights</h2>
<p>You can ask us to show, correct or delete your personal data (except records we must keep by law), or withdraw consent, by writing to <a href="mailto:{EMAIL}">{EMAIL}</a>. We reply within 30 days.</p>
<h2>Cookies</h2>
<p>This website doesn't use tracking or advertising cookies.</p>
<h2>Grievance officer</h2>
<p>{NAME} · <a href="mailto:{EMAIL}">{EMAIL}</a> · {PHONE}</p>
</article></main>
"""

refund_body = f"""
<main class="wrap"><article class="doc">
<h1>Cancellation and Refund Policy</h1>
<p class="upd">Last updated: {UPDATED}</p>
<p>Our templates are digital files delivered instantly, so they can't be returned. We still want you to be happy with what you bought.</p>
<h2>Cancellation</h2>
<p>Because delivery is instant, an order can't be cancelled once payment is complete. If you paid by mistake and haven't opened the download link, contact us within 24 hours and we'll cancel and refund it in full.</p>
<h2>Refunds</h2>
<p>You're eligible for a full refund if, within <b>7 days of purchase</b>:</p>
<ul>
<li>the file doesn't open or the formulas don't work, and we can't fix it within 3 working days of your report; or</li>
<li>you were charged twice for the same order; or</li>
<li>you paid but didn't receive the download link and we can't deliver it within 24 hours.</li>
</ul>
<p>We don't offer refunds if you change your mind after downloading, or if the template works as described but doesn't suit your needs. Read the product description and try the free GST Invoice Lite first if you're unsure.</p>
<h2>How to request a refund</h2>
<p>Send your Razorpay payment ID and a short description of the problem to <a href="mailto:{EMAIL}">{EMAIL}</a> or WhatsApp {PHONE}.</p>
<h2>Refund timeline</h2>
<p>Approved refunds are issued within 2 working days to the original payment method. The money usually reaches your account within <b>5 to 7 working days</b> after that, depending on your bank.</p>
</article></main>
"""

shipping_body = f"""
<main class="wrap"><article class="doc">
<h1>Shipping and Delivery Policy</h1>
<p class="upd">Last updated: {UPDATED}</p>
<p>Kanakku Sheets sells only digital products. Nothing is shipped physically, and there are no shipping charges.</p>
<h2>How you receive your order</h2>
<ul>
<li>After a successful payment, your download link appears on the payment confirmation screen.</li>
<li>We also send the link to the email address or WhatsApp number you entered at checkout, usually within minutes and always within <b>24 hours</b>.</li>
<li>The file is an Excel workbook (.xlsx). Bundles come as a zipped folder.</li>
</ul>
<h2>Delivery area</h2>
<p>Digital delivery works anywhere in India. Payments are accepted in Indian Rupees.</p>
<h2>Didn't get your file?</h2>
<p>Check your spam folder first. Then message us on WhatsApp at {PHONE} or email <a href="mailto:{EMAIL}">{EMAIL}</a> with your Razorpay payment ID, and we'll send the link again. If we can't deliver within 24 hours of your message, you get a full refund under our <a href="refund.html">Cancellation and Refund Policy</a>.</p>
</article></main>
"""

pages = {
    "index.html": ("Kanakku Sheets — Excel templates for GST, accounts and TDS", "Ready-to-use Excel templates for GST billing, cash book, TDS register, inventory and personal budgets. Instant download. Made in Chennai.", index_body),
    "about.html": ("About us — Kanakku Sheets", "About Kanakku Sheets, a Chennai maker of Excel finance templates.", about_body),
    "contact.html": ("Contact us — Kanakku Sheets", "Contact Kanakku Sheets by WhatsApp, phone or email.", contact_body),
    "terms.html": ("Terms and Conditions — Kanakku Sheets", "Terms and conditions for buying Kanakku Sheets templates.", terms_body),
    "privacy.html": ("Privacy Policy — Kanakku Sheets", "How Kanakku Sheets collects and uses personal data.", privacy_body),
    "refund.html": ("Cancellation and Refund Policy — Kanakku Sheets", "Cancellation and refund policy for Kanakku Sheets digital templates.", refund_body),
    "shipping.html": ("Shipping and Delivery Policy — Kanakku Sheets", "How Kanakku Sheets delivers digital templates.", shipping_body),
}
pages.update(detail_pages(PRODUCTS, inr, buy, price_html=price_html, offer=OFFER))

import glob, json, re, html as _h
PROD_LINK = {k: v[0] for k, v in DETAIL.items()}
PROD_LINK.update({"B1": "index.html#templates", "FREE": "index.html#free"})
arts = []
for f in sorted(glob.glob(os.path.join(SRC, "articles", "*.json"))):
    a = json.load(open(f, encoding="utf-8"))
    if a.get("status", "ready") not in ("ready", "published"):
        continue
    body = a["html"]
    body = re.sub(r'\.\./index\.html#p([1-8])', lambda m: PROD_LINK["P" + m.group(1)], body)
    body = body.replace('href="../free/"', 'href="index.html#free"').replace("href='../free/'", "href='index.html#free'")
    body = body.replace('href="../index.html', 'href="index.html')
    plink = PROD_LINK.get(a.get("product", ""), "index.html#templates")
    pname = next((n for i, n, *_ in PRODUCTS if i == a.get("product")), "our Excel templates")
    page_body = f"""
<main class="wrap">
<nav class="crumbs"><a href="index.html">Home</a> › <a href="guides.html">Guides</a> › {_h.escape(a["title"])}</nav>
<div class="doc article">{body}
<div class="cta-box"><b>Save time with a ready-made template</b><p>{_h.escape(pname)}: sample data, Start Here sheet, works in Excel and Google Sheets.</p><a class="btn warm" href="{plink}">See the template</a></div>
</div>
</main>"""
    pages[a["slug"] + ".html"] = (a["title"] + " | Kanakku Sheets", a.get("metaDescription", ""), page_body)
    arts.append(a)
arts.sort(key=lambda a: a.get("createdAt", 0), reverse=True)
items = "".join(f'<a class="g-item" href="{a["slug"]}.html"><h3>{_h.escape(a["title"])}</h3><p>{_h.escape(a.get("metaDescription", ""))}</p><span>Read guide →</span></a>' for a in arts)
pages["guides.html"] = ("GST, TDS and Excel guides | Kanakku Sheets", "Free, practical guides on GST invoices, GSTR-1, TDS rates and Excel formulas for Indian traders, accountants and CA students.",
    f'<main class="wrap"><section class="block"><div class="sec-head"><h2>Guides</h2><p>Free, practical help for GST, TDS and Excel.</p></div><div class="g-list">{items or "<p>Guides coming soon.</p>"}</div></section></main>')
for fn, (t, d, b) in pages.items():
    with open(os.path.join(OUT, fn), "w", encoding="utf-8") as f:
        f.write(page(t, d, b, "" if fn == "index.html" else fn))
print("ok", len(pages))

urls = "".join(f"<url><loc>{BASE}/{'' if fn == 'index.html' else fn}</loc><lastmod>2026-12-07</lastmod></url>" for fn in pages)
open(os.path.join(OUT, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + urls + "</urlset>")
open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
