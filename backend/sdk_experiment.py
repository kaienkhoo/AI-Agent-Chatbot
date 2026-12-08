import asyncio
import os
from dotenv import load_dotenv
from agents import Agent, Runner, ModelSettings
from agents.decorators import tool
from db import find_product_db, find_order_db, prepare_order_db
from pydantic import BaseModel, ValidationError
from typing import Literal
from schemas import ChatHistory, PrepareOrderRequest
from agent_tools import require_demo_ordering
from dataclasses import dataclass
from agents import RunContextWrapper


@dataclass
class AgentContext:
    created_draft: dict | None = None


load_dotenv()


class AgentResponse(BaseModel):
    answer: str
    status: Literal["success", "not_found", "needs_clarification"]


AGENT_INSTRUCTIONS = """
You are a customer support assistant for an online store.

Use the available tools to look up products and orders.
For questions about current prices, inventory, or order status,
retrieve the relevant information rather than relying on
previous conversation messages.

Only state product and order facts supported by tool results.
Do not invent unavailable information.

If a record cannot be found, explain that clearly.
Keep your answers concise and helpful.

When the customer explicitly requests to purchase a product,
you may use prepare_order to create a pending draft.

Only prepare a draft when the product ID and quantity are clear.
If either is unclear, ask the customer for clarification.
Do not guess a product ID or quantity.

Preparing a draft does not place an order.
Tell the customer to review the draft and explicitly confirm
through the application's confirmation interface.

Never claim an order has been placed just because a draft exists.
"""


@tool
def get_product(product_id: int) -> dict:
    """Retrieve a product by its ID.

    Returns product information if found, or an error
    dictionary if the product does not exist.
    """

    result = find_product_db(product_id)

    print(f"get_product({product_id}) -> {result}")

    if result is None:
        return {
            "error": "product_not_found",
            "product_id": product_id,
        }

    return result


@tool
def get_order(order_id: int) -> dict:
    """Retrieve an order by its ID.

    Returns order information if found, or an error
    dictionary if the order does not exist.
    """

    result = find_order_db(order_id)

    print(f"get_order({order_id}) -> {result}")

    if result is None:
        return {
            "error": "order_not_found",
            "order_id": order_id,
        }

    return result


@tool
def prepare_order_tool(
    ctx: RunContextWrapper[AgentContext], product_id: int, quantity: int
) -> dict:
    """Prepare an order draft using product ID and quantity.

    Returns order draft if created, or an error
    dictionary if the order creation failed.
    """
    require_demo_ordering()

    try:
        validated = PrepareOrderRequest(product_id=product_id, quantity=quantity)
    except ValidationError:
        return {"error": "invalid_order_arguments"}

    if ctx.context.created_draft is not None:
        return {"error": "draft_already_prepared"}

    try:
        draft = prepare_order_db(validated.product_id, validated.quantity)

        ctx.context.created_draft = draft

        return draft
    except ValueError:
        return {"error": "product_unavailable_or_insufficient_stock"}


available_tools = [get_product, get_order]

if os.getenv("ENABLE_DEMO_ORDERS", "").lower() == "true":
    available_tools.append(prepare_order_tool)

agent = Agent(
    name="Customer support assistant",
    instructions=AGENT_INSTRUCTIONS,
    model_settings=ModelSettings(parallel_tool_calls=False),
    tools=available_tools,
    output_type=AgentResponse,
)


async def run_sdk_agent(request: ChatHistory):
    context = AgentContext()

    first = await Runner.run(
        agent,
        [{"role": c.role, "content": c.content} for c in request.chats],
        max_turns=4,
        context=context,
    )

    return {
        "answer": first.final_output.answer,
        "status": first.final_output.status,
        "order_draft": context.created_draft,
    }
