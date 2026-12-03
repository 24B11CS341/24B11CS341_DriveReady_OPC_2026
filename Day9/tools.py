import csv, logging, os, smtplib
from email.message import EmailMessage

import chromadb
import gspread
from dotenv import load_dotenv
from langchain.tools import tool
from langchain_groq import ChatGroq

load_dotenv()                                   # reads all keys from .env (never uploaded)
log = logging.getLogger("team")
llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0.2, max_retries=3)

# ---------------------------------------------------------------- business data
CATALOGUE = {
    "spiral notebook": 85,
    "a4 paper ream": 320,
    "gel pen pack": 150,
    "highlighter set": 180,
    "stapler": 240,
    "sticky notes": 95,
    "geometry box": 160,
    "whiteboard markers": 120,
    "permanent marker": 35,
    "file folders": 110,
}

HOURS = {"monday": "9:00 AM to 8:30 PM", "tuesday": "9:00 AM to 8:30 PM",
         "wednesday": "9:00 AM to 8:30 PM", "thursday": "9:00 AM to 8:30 PM",
         "friday": "9:00 AM to 8:30 PM", "saturday": "9:00 AM to 8:30 PM",
         "sunday": "10:00 AM to 4:00 PM"}

FAQS = {
    "delivery":      "We deliver locally within city limits. Home delivery is free for orders above Rs 500, and Rs 40 for orders of Rs 500 or below.",
    "out_of_city":   "We only deliver within local city limits and do not ship outside the city.",
    "payment":       "We accept UPI, cash on delivery and cards. Orders above Rs 1,000 need a 50% advance by UPI.",
    "cancellation":  "Cancellation is free up to 12 hours before the scheduled delivery or pickup time. After that, the advance is not refunded.",
    "bulk_discount": "A 10% bulk discount applies automatically for 10 or more of the same item, or when the order subtotal is above Rs 1,000.",
    "returns":       "Damaged or defective items are replaced free within 3 days with the original receipt.",
    "custom_print":  "Custom notebook cover printing and school branding need 48 hours' notice and a minimum of 20 units.",
    "gift_wrapping": "Gift wrapping is free on request for geometry boxes and highlighter sets.",
    "hours":         "Opening hours: Monday to Saturday 9:00 AM to 8:30 PM, Sunday 10:00 AM to 4:00 PM.",
    "pickup":        "Store pickup is free during opening hours.",
    "same_day":      "Orders placed before 3:00 PM are delivered the same evening; later orders are delivered the next morning.",
    "gst_invoice":   "GST tax invoices are provided for office and school bulk orders on request.",
    "school_kits":   "Back-to-school stationery kits can be packed together when ordered 24 hours ahead.",
    "paper_quality": "Our A4 paper reams are 75 GSM bright white sheets, suitable for laser and inkjet printers.",
    "pen_refills":   "Gel pens and permanent markers are sold in sealed packs; loose refills are not stocked.",
    "unlisted":      "For products we don't list (laptops, electronics, textbooks) we say we will check with the store manager.",
}

client = chromadb.PersistentClient(path="data/chroma")
faq = client.get_or_create_collection(name="brightpage_faq")
faq.upsert(ids=list(FAQS.keys()), documents=list(FAQS.values()))


def calc_total(item: str, qty: int, delivery_type: str = "store_pickup") -> int:
    """One pricing rule used by both the quote tool and the saved order."""
    subtotal = CATALOGUE[item] * qty
    if qty >= 10 or subtotal > 1000:
        subtotal = round(subtotal * 0.9)               # 10% bulk discount
    fee = 40 if delivery_type == "home_delivery" and subtotal <= 500 else 0
    return subtotal + fee


# ---------------------------------------------------------------- agent tools
@tool
def get_price(item: str, qty: int = 1, delivery_type: str = "store_pickup") -> str:
    """Get the total price in rupees for a quantity of one catalogue item, with the
    bulk discount and delivery fee already applied.

    Args:
        item: Catalogue item, e.g. "spiral notebook", "a4 paper ream", "gel pen pack"
        qty: How many the customer wants
        delivery_type: "store_pickup" or "home_delivery"
    """
    key = item.lower().strip()
    if key not in CATALOGUE:
        return f"'{item}' is not in our catalogue. We have: {', '.join(CATALOGUE)}."
    return f"{qty} x {key} = Rs {calc_total(key, qty, delivery_type)} ({delivery_type.replace('_', ' ')})"


@tool
def is_open(day: str) -> str:
    """Check the store's opening hours for a day of the week, e.g. "sunday"."""
    hours = HOURS.get(day.lower().strip())
    return f"Open {hours} on {day}." if hours else f"'{day}' is not a day of the week."


@tool
def search_faq(question: str) -> str:
    """Search BrightPage's policies and FAQs: delivery, payment, cancellation, bulk
    discount, returns, custom printing, gift wrapping, GST invoice.
    Use for questions about rules or policies, not for prices or opening hours."""
    results = faq.query(query_texts=[question], n_results=3)
    return "\n".join(results["documents"][0])


# ---------------------------------------------------------------- adapters
ORDER_FIELDS = ["name", "item", "qty", "date", "delivery_type", "total"]


def save_order_csv(order: dict, path: str = "data/orders.csv") -> None:
    """Local backup: append one approved order to a CSV file."""
    os.makedirs("data", exist_ok=True)
    is_new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=ORDER_FIELDS)
        if is_new:
            writer.writeheader()
        writer.writerow(order)


_sheet = None

def _get_sheet():
    """Connect to the Google Sheet on first use, so a missing key file or an
    unshared Sheet is handled at save time and does not crash the bot at start-up."""
    global _sheet
    if _sheet is None:
        gc = gspread.service_account(filename="credentials.json")
        _sheet = gc.open_by_key(os.environ["SHEET_ID"]).sheet1
    return _sheet


def save_order(order: dict) -> None:
    row = [order[k] for k in ORDER_FIELDS]
    try:
        _get_sheet().append_row(row)
        log.info("sheets: row added for %s", order["name"])
    except Exception:
        log.exception("Sheets failed; saved to CSV instead")
        save_order_csv(order)


def send_email(to: str, subject: str, body: str) -> None:
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = os.environ["GMAIL_ADDRESS"], to, subject
    msg.set_content(body)
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(os.environ["GMAIL_ADDRESS"], os.environ["GMAIL_APP_PASSWORD"])
            server.send_message(msg)
        log.info("gmail: sent '%s'", subject)
    except Exception:
        log.exception("Email failed")       # the order is already saved; don't stop the team
