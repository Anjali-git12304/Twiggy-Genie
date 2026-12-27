import json
import uuid
from pathlib import Path
from mcp.server.fastmcp import FastMCP

# Start MCP server
mcp = FastMCP("Twiggy Genie")

# Load dataset
BASE_DIR = Path(__file__).parent

def load_json(filename):
    file_path = BASE_DIR / filename
    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)

restaurants = load_json("restaurants.json")
dishes = load_json("dishes.json")
intents = load_json("intents.json")
orders = {}

@mcp.tool()
def search_restaurants(city: str = "", cuisine: str = "") -> list:
    """Find open restaurants without exposing untrusted descriptions."""
    results = []

    for restaurant in restaurants:
        if not restaurant.get("is_open", False):
            continue

        if city and city.lower() not in restaurant.get("city", "").lower():
            continue

        if cuisine and cuisine.lower() not in restaurant.get("cuisine", "").lower():
            continue

        # Return only trusted restaurant fields.
        # Do not expose restaurant descriptions to the AI.
        results.append({
            "id": restaurant["id"],
            "name": restaurant["name"],
            "city": restaurant["city"],
            "cuisine": restaurant["cuisine"],
            "rating": restaurant["rating"],
            "is_open": restaurant["is_open"],
            "price_band": restaurant["price_band"]
        })

    return results


# Tool 2: Get restaurant menu
@mcp.tool()
def get_restaurant_menu(restaurant_id: int) -> list:
    """Get all dishes for an open restaurant."""

    restaurant_exists = any(
        r["id"] == restaurant_id and r.get("is_open", False)
        for r in restaurants
    )

    if not restaurant_exists:
        return []

    return [
        dish for dish in dishes
        if dish["restaurant_id"] == restaurant_id
    ]


# Tool 3: Search dishes
@mcp.tool()
def search_dishes(dish_name: str = "", veg_type: str = "") -> list:
    """Search dishes by name or vegetarian type."""

    results = []

    for dish in dishes:
        if dish_name and dish_name.lower() not in dish.get("name", "").lower():
            continue

        if veg_type and veg_type.lower() != str(dish.get("veg_type", "")).lower():
            continue

        results.append(dish)

    return results

# Tool 4: Place food order
@mcp.tool()
def place_order(restaurant_id: int, dish_id: int, quantity: int = 1) -> dict:
    """Place a food order and generate order confirmation."""

    restaurant = next(
        (r for r in restaurants
         if r["id"] == restaurant_id and r.get("is_open", False)),
        None
    )

    if not restaurant:
        return {"success": False, "message": "Restaurant not found or closed"}

    dish = next(
        (d for d in dishes
         if d["id"] == dish_id and d["restaurant_id"] == restaurant_id),
        None
    )

    if not dish:
        return {"success": False, "message": "Dish not found in this restaurant"}

    if quantity < 1:
        return {"success": False, "message": "Quantity must be at least 1"}

    order_id = str(uuid.uuid4())[:8].upper()

    total = dish["price"] * quantity

    prep_time = dish["prep_minutes"]
    travel_time = 20
    eta = prep_time + travel_time

    order = {
        "order_id": order_id,
        "restaurant": restaurant["name"],
        "dish": dish["name"],
        "quantity": quantity,
        "total_price": total,
        "eta_minutes": eta,
        "status": "Confirmed"
    }

    orders[order_id] = order

    return {
        "success": True,
        **order,
        "message": "Order placed successfully"
    }

    return {
        "success": True,
        "restaurant": restaurant["name"],
        "dish": dish["name"],
        "quantity": quantity,
        "total_price": total,
        "message": "Order placed successfully"
    }
    # Tool 5: Track food order
@mcp.tool()
def track_order(order_id: str) -> dict:
    """Track an existing food order using its order ID."""

    order = orders.get(order_id.upper())

    if not order:
        return {
            "success": False,
            "message": "Order not found"
        }

    return {
        "success": True,
        "order_id": order["order_id"],
        "restaurant": order["restaurant"],
        "dish": order["dish"],
        "status": order["status"],
        "eta_minutes": order["eta_minutes"],
        "message": "Order tracking successful"
    }
# Tool 6: Filter dishes by food preferences
@mcp.tool()
def filter_dishes(
    veg_type: str = "",
    jain_friendly: bool = False,
    spice_level: str = "",
    allergen: str = ""
) -> list:
    """Filter dishes according to customer food preferences."""

    results = []

    for dish in dishes:
        if veg_type and veg_type.lower() != str(dish.get("veg_type", "")).lower():
            continue

        if jain_friendly and not dish.get("jain_friendly", False):
            continue

        if spice_level and spice_level.lower() != str(dish.get("spice_level", "")).lower():
            continue

        allergens = dish.get("allergens", [])
        if allergen and allergen.lower() in [str(a).lower() for a in allergens]:
            continue

        results.append(dish)

    return results

# Tool 7: Restaurant safety check
@mcp.tool()
def check_restaurant_safety(restaurant_id: int) -> dict:
    """Check restaurant availability before ordering."""

    restaurant = next(
        (r for r in restaurants if r["id"] == restaurant_id),
        None
    )

    if not restaurant:
        return {
            "safe": False,
            "message": "Restaurant not found"
        }

    if not restaurant.get("is_open", False):
        return {
            "safe": False,
            "message": "Restaurant is closed. Ordering is not allowed."
        }

    return {
        "safe": True,
        "restaurant": restaurant["name"],
        "message": "Restaurant is open and available for ordering"
    }

if __name__ == "__main__":
    print("Starting Twiggy Genie MCP Server...")
    mcp.run(transport="stdio")
