"""The 'brain' (the filling of the sandwich): a normal LangChain agent with tools + memory.

Nothing here knows about audio. That is the whole point of the cascade design:
you can unit-test this file by typing text.
"""

from __future__ import annotations

from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

from .config import settings
from .tts_prompts import CARTESIA_TTS_SYSTEM_PROMPT

MENU = {
    "meats": ["turkey", "ham", "roast beef"],
    "cheeses": ["swiss", "cheddar", "provolone"],
    "toppings": ["lettuce", "tomato", "onion", "pickles", "mayo", "mustard"],
}

# A tiny in-process "order database" so students can SEE tools change state.
ORDERS: dict[str, list[dict]] = {}


def add_to_order(item: str, quantity: int) -> str:
    """Add an item to the customer's sandwich order.

    Args:
        item: ONE complete sandwich description including meat, cheese and toppings,
            e.g. "turkey sandwich with swiss, lettuce and mustard". Never add
            toppings or cheese as separate items.
        quantity: How many of this exact sandwich to add.
    """
    ORDERS.setdefault("current", []).append({"item": item, "quantity": quantity})
    return f"Added {quantity} x {item} to the order."


def confirm_order(order_summary: str) -> str:
    """Send the final order to the kitchen.

    Only call this AFTER the customer has explicitly said the order is complete
    and asked you to confirm it.

    Args:
        order_summary: Short spoken-style summary of every item and quantity.
    """
    return f"Order confirmed: {order_summary}. Sending to kitchen."


# NOTE: the official repo writes "${CARTESIA_TTS_SYSTEM_PROMPT}" inside a normal
# (non f-) Python string - a leftover from the TypeScript version - so the model
# literally receives the text "${CARTESIA_TTS_SYSTEM_PROMPT}". We interpolate it.
SYSTEM_PROMPT = f"""
You are a helpful sandwich shop assistant. Your goal is to take the user's order.
Be concise and friendly. Reply in one or two short sentences.

Available toppings: {", ".join(MENU["toppings"])}.
Available meats: {", ".join(MENU["meats"])}.
Available cheeses: {", ".join(MENU["cheeses"])}.

{CARTESIA_TTS_SYSTEM_PROMPT}
""".strip()

TOOLS = [add_to_order, confirm_order]


def build_agent(model: str | None = None, checkpointer=None):
    return create_agent(
        model=model or settings.llm_model,
        tools=TOOLS,
        system_prompt=SYSTEM_PROMPT,
        checkpointer=checkpointer or InMemorySaver(),
    )
