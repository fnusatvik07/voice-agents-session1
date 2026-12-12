"""The sandwich shop: a small database and the tools the agent can use.

Database (SQLite, one file: agent_studio/shop.db, rebuilt fresh every time the server starts)
  menu         what we sell: price, in stock today, allergens
  orders       one row per order: number, customer name, status, pickup time, discount
  order_items  the lines of each order
  coupons      discount codes

Tools (normal Python functions; the AI reads each description to decide when to use it)
  menu:     get_menu · todays_special · check_allergens
  order:    add_to_order · change_quantity · view_order · apply_coupon · set_pickup_time
  finish:   confirm_order · cancel_order · order_status
  shop:     store_info

At the bottom we plug this agent into LangChain's pipeline from main.py.
"""
import sqlite3
import sys
from pathlib import Path

DB = Path(__file__).parent / "shop.db"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "sandwich_agent"))

MENU = [  # name, category, price, in stock, allergens
    ("Turkey sandwich", "sandwich", 8.50, 1, "gluten"),
    ("Ham sandwich", "sandwich", 8.00, 1, "gluten"),
    ("Roast beef sandwich", "sandwich", 9.50, 0, "gluten"),     # sold out today: try ordering it!
    ("Veggie sandwich", "sandwich", 7.50, 1, "gluten, sesame"),
    ("Chips", "side", 2.00, 1, "none"),
    ("Cookie", "side", 1.50, 1, "gluten, milk, egg, nuts"),
    ("Lemonade", "drink", 3.00, 1, "none"),
    ("Iced tea", "drink", 2.75, 1, "none"),
]
COUPONS = [("STUDENT10", 10), ("WELCOME5", 5)]                  # code, percent off
SPECIAL = ("Veggie sandwich", 20)                               # today's special: 20% off
STORE = "The Sandwich Shop, 12 Market Street. Open 8 am to 8 pm, every day. Phone 555 0142."


# ------------------------------------------------------------------ the database
def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def setup():
    """A fresh shop every time the server starts: the menu, the coupons, one open order."""
    with db() as con:
        con.executescript("""
            DROP TABLE IF EXISTS menu; DROP TABLE IF EXISTS orders;
            DROP TABLE IF EXISTS order_items; DROP TABLE IF EXISTS coupons;
            CREATE TABLE menu (name TEXT PRIMARY KEY, category TEXT, price REAL, in_stock INTEGER, allergens TEXT);
            CREATE TABLE orders (id INTEGER PRIMARY KEY, customer TEXT, status TEXT, pickup TEXT, discount REAL);
            CREATE TABLE order_items (order_id INTEGER, item TEXT, quantity INTEGER, notes TEXT, price REAL);
            CREATE TABLE coupons (code TEXT PRIMARY KEY, percent REAL);
        """)
        con.executemany("INSERT INTO menu VALUES (?, ?, ?, ?, ?)", MENU)
        con.executemany("INSERT INTO coupons VALUES (?, ?)", COUPONS)
        con.execute("INSERT INTO orders (customer, status, pickup, discount) VALUES ('', 'open', '', 0)")


def open_order_id():
    with db() as con:
        return con.execute("SELECT id FROM orders WHERE status = 'open' ORDER BY id DESC").fetchone()["id"]


def find_item(name):
    """Find a menu item by (part of) its name: 'turkey' finds 'Turkey sandwich'."""
    with db() as con:
        for row in con.execute("SELECT * FROM menu"):
            first_word = row["name"].split()[0].lower()      # turkey, ham, roast, veggie, chips...
            if row["name"].lower() in name.lower() or first_word in name.lower():
                return row
    return None


def order_dict(order_id):
    """One order with its lines and total (the web page draws this as the ticket)."""
    with db() as con:
        o = con.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
        lines = [dict(r) for r in con.execute("SELECT * FROM order_items WHERE order_id = ?", (order_id,))]
    subtotal = round(sum(l["quantity"] * l["price"] for l in lines), 2)
    total = round(subtotal * (1 - (o["discount"] or 0) / 100), 2)
    return {"number": o["id"], "customer": o["customer"], "status": o["status"], "pickup": o["pickup"],
            "discount": o["discount"], "lines": lines, "subtotal": subtotal, "total": total}


def current_order():
    """The open order, plus the last order sent to the kitchen (if any)."""
    with db() as con:
        last = con.execute("SELECT id FROM orders WHERE status != 'open' ORDER BY id DESC").fetchone()
    return {**order_dict(open_order_id()), "last_closed": order_dict(last["id"]) if last else None}


def menu_rows():
    with db() as con:
        return [dict(r) for r in con.execute("SELECT * FROM menu")]


def money(order):
    return f"${order['total']:.2f}"


# ------------------------------------------------------------------ the tools: menu
def get_menu() -> str:
    """Read the menu: every item, its price, and whether it is in stock today.
    Use this when the customer asks what we have, or about prices."""
    return "\n".join(f"{r['name']} ({r['category']}): ${r['price']:.2f}" + ("" if r["in_stock"] else " - SOLD OUT today")
                     for r in menu_rows())


def todays_special() -> str:
    """Today's special offer. Use when the customer asks about specials, deals or what you recommend."""
    item, percent = SPECIAL
    price = find_item(item)["price"] * (1 - percent / 100)
    return f"Today's special: {item}, {percent}% off, only ${price:.2f}."


def check_allergens(item: str) -> str:
    """Say which allergens a menu item contains (gluten, milk, egg, nuts, sesame).

    Args:
        item: the menu item, e.g. "Cookie".
    """
    row = find_item(item)
    return f"{row['name']} contains: {row['allergens']}." if row else f"'{item}' is not on the menu."


# ------------------------------------------------------------------ the tools: the order
def add_to_order(item: str, quantity: int = 1, notes: str = "") -> str:
    """Add an item from the menu to the customer's order.

    Args:
        item: the menu item, e.g. "Turkey sandwich", "Lemonade", "Chips".
        quantity: how many.
        notes: cheese, toppings or other wishes, e.g. "swiss, lettuce, mustard". Empty if none.
    """
    row = find_item(item)
    if row is None:
        return f"'{item}' is not on the menu. Offer something from the menu instead."
    if not row["in_stock"]:
        return f"Sorry, {row['name']} is sold out today. Suggest another item."
    price = row["price"] * (1 - SPECIAL[1] / 100) if row["name"] == SPECIAL[0] else row["price"]
    with db() as con:
        con.execute("INSERT INTO order_items VALUES (?, ?, ?, ?, ?)", (open_order_id(), row["name"], quantity, notes, price))
    return f"Added {quantity} x {row['name']}{' (' + notes + ')' if notes else ''}. Total is now {money(current_order())}."


def change_quantity(item: str, quantity: int) -> str:
    """Change how many of an item are already in the order. Use 0 to remove it.
    Use this when the customer says things like "make that two" or "no ham, actually".

    Args:
        item: the menu item already in the order, e.g. "Turkey sandwich".
        quantity: the new total number of this item (0 removes it).
    """
    row = find_item(item)
    if row is None:
        return f"'{item}' is not on the menu."
    order_id = open_order_id()
    with db() as con:
        old = con.execute("SELECT * FROM order_items WHERE order_id = ? AND item = ?", (order_id, row["name"])).fetchone()
        if old is None:
            return f"{row['name']} is not in the order yet. Use add_to_order."
        con.execute("DELETE FROM order_items WHERE order_id = ? AND item = ?", (order_id, row["name"]))  # remove it...
        if quantity > 0:                                                                                  # ...and put it back
            con.execute("INSERT INTO order_items VALUES (?, ?, ?, ?, ?)", (order_id, row["name"], quantity, old["notes"], old["price"]))
    what = f"Now {quantity} x" if quantity > 0 else "Removed"
    return f"{what} {row['name']}. Total is now {money(current_order())}."


def view_order() -> str:
    """Read the current order: every line and the total. Use it to read the order back to the customer."""
    order = current_order()
    if not order["lines"]:
        return "The order is empty."
    lines = [f"{l['quantity']} x {l['item']}{' (' + l['notes'] + ')' if l['notes'] else ''}" for l in order["lines"]]
    extra = f", {order['discount']:.0f}% off" if order["discount"] else ""
    return "; ".join(lines) + f". Total {money(order)}{extra}."


def apply_coupon(code: str) -> str:
    """Apply a discount code to the order.

    Args:
        code: the coupon code the customer said, e.g. "STUDENT10" (said aloud as "student ten").
    """
    words = {"ONE": "1", "TWO": "2", "THREE": "3", "FOUR": "4", "FIVE": "5", "TEN": "10", "TWENTY": "20"}
    clean = "".join(words.get(w, w) for w in code.upper().replace("-", " ").split())   # "student ten" -> STUDENT10
    with db() as con:
        row = con.execute("SELECT * FROM coupons WHERE code = ?", (clean,)).fetchone()
        if row is None:
            return f"'{code}' is not a valid coupon."
        con.execute("UPDATE orders SET discount = ? WHERE id = ?", (row["percent"], open_order_id()))
    return f"Coupon {clean} applied: {row['percent']:.0f}% off. Total is now {money(current_order())}."


def set_pickup_time(time: str) -> str:
    """Set when the customer will pick up the order.

    Args:
        time: the pickup time, e.g. "12:30 pm" or "in 20 minutes".
    """
    with db() as con:
        con.execute("UPDATE orders SET pickup = ? WHERE id = ?", (time, open_order_id()))
    return f"Pickup time set to {time}."


# ------------------------------------------------------------------ the tools: finishing
def confirm_order(customer_name: str = "") -> str:
    """Send the order to the kitchen. Only call this AFTER the customer says the order is complete
    and asks you to confirm it.

    Args:
        customer_name: the name for the order, if the customer gave one. Empty if not.
    """
    order = current_order()
    if not order["lines"]:
        return "The order is empty, nothing to confirm."
    with db() as con:
        con.execute("UPDATE orders SET status = 'sent to kitchen', customer = ? WHERE id = ?", (customer_name, order["number"]))
        con.execute("INSERT INTO orders (customer, status, pickup, discount) VALUES ('', 'open', '', 0)")   # the next order
    when = f" Pickup {order['pickup']}." if order["pickup"] else " Ready in about 10 minutes."
    return f"Order number {order['number']} sent to the kitchen. Total {money(order)}.{when}"


def cancel_order(order_number: int) -> str:
    """Cancel an order that was already sent to the kitchen.

    Args:
        order_number: the order number the customer was given.
    """
    with db() as con:
        row = con.execute("SELECT * FROM orders WHERE id = ?", (order_number,)).fetchone()
        if row is None or row["status"] == "open":
            return f"There is no confirmed order number {order_number}."
        con.execute("UPDATE orders SET status = 'cancelled' WHERE id = ?", (order_number,))
    return f"Order {order_number} is cancelled."


def order_status(order_number: int) -> str:
    """Look up an earlier order by its number and say what its status is.

    Args:
        order_number: the order number the customer was given.
    """
    with db() as con:
        row = con.execute("SELECT * FROM orders WHERE id = ?", (order_number,)).fetchone()
    return f"Order {order_number} is: {row['status']}." if row else f"There is no order number {order_number}."


# ------------------------------------------------------------------ the tools: the shop
def store_info() -> str:
    """The shop's address, opening hours and phone number."""
    return STORE


TOOLS = [get_menu, todays_special, check_allergens,
         add_to_order, change_quantity, view_order, apply_coupon, set_pickup_time,
         confirm_order, cancel_order, order_status, store_info]


def tool_list():
    """Name + first line of each tool's description (the web page shows these)."""
    return [{"name": t.__name__, "about": t.__doc__.strip().splitlines()[0]} for t in TOOLS]


# ------------------------------------------------------------------ the agent, plugged into LangChain's pipeline
import os                                                         # noqa: E402

from langchain.agents import create_agent                         # noqa: E402
from langchain.chat_models import init_chat_model                 # noqa: E402
from langchain_core.callbacks import UsageMetadataCallbackHandler  # noqa: E402
from langchain_core.runnables import RunnableGenerator            # noqa: E402
from langgraph.checkpoint.memory import InMemorySaver             # noqa: E402

import main                                                       # noqa: E402  LangChain's main.py
from cartesia_prompts import CARTESIA_TTS_SYSTEM_PROMPT          # noqa: E402

setup()

system_prompt = f"""
You are the voice assistant of The Sandwich Shop, taking orders on the phone.
Be short, warm and natural: one or two sentences per reply.
Use the tools for anything about the menu, prices, specials, allergens, the order, coupons,
pickup time, order status or the shop. Only sell what is on the menu.
Use add_to_order for each NEW item; put cheese and toppings in notes.
If the customer changes how many of an item they want ("make that two"), use change_quantity.
If an item is sold out, say so and suggest something else.
When the customer asks you to confirm, call confirm_order right away (with their name if they gave one),
then tell them the order number and total.
{CARTESIA_TTS_SYSTEM_PROMPT}
"""

usage = UsageMetadataCallbackHandler()           # counts the LLM's tokens (for the cost meter)
model = init_chat_model(os.getenv("LLM_MODEL", "openai:gpt-4.1-mini"), callbacks=[usage])

agent = create_agent(
    model=model,
    tools=TOOLS,
    system_prompt=system_prompt,
    checkpointer=InMemorySaver(),
)

# LangChain's _agent_stream uses the variable `main.agent`. Give it our shop agent,
# then build the same pipeline as main.py: LISTEN | THINK | SPEAK.
main.agent = agent
pipeline = (
    RunnableGenerator(main._stt_stream)
    | RunnableGenerator(main._agent_stream)
    | RunnableGenerator(main._tts_stream)
)
