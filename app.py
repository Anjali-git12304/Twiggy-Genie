import sys
from pathlib import Path
import streamlit as st
import auth
import signup
import login

# Connect the web app to our backend
sys.path.insert(0, str(Path(__file__).parent / "twiggy_genie_v1"))
import server

st.set_page_config(page_title="Twiggy Genie", page_icon="🍔", layout="wide")

# LOGIN AND SIGNUP CONTROL

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "auth_page" not in st.session_state:
    st.session_state.auth_page = "Login"

if not st.session_state.logged_in:

    if st.session_state.auth_page == "Login":
        login.show_login()
    else:
        signup.show_signup()

    st.stop()

# TWIGGY GENIE DASHBOARD DESIGN

st.markdown("""
<style>
.stApp {
    background-color: #000000;
}

.block-container {
    max-width: 1200px;
    padding-top: 2rem;
}

h1, h2, h3 {
    color: #9C4615;
    font-weight: bold;
}

p, label {
    color: #444444;
}

div.stButton > button {
    background-color: #000000;
    color: white;
    border: none;
    border-radius: 10px;
    height: 45px;
    font-weight: bold;
}

div.stButton > button:hover {
    background-color: #000000;
    color: white;
}

div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div {
    background-color: #FFFFFF;
    border-radius: 8px;
}

section[data-testid="stSidebar"] {
    background-color: #000000;
}
section[data-testid="stSidebar"] div.stButton > button {
    background-color: #E87524;
    color: white;
    font-weight: bold;
    border-radius: 10px;
    height: 45px;
}
</style>
""", unsafe_allow_html=True)

# SIDEBAR

#st.sidebar.success(
 #   f"Welcome {st.session_state.get('user_name', 'User')}!"

#)
st.sidebar.markdown(
    f"""
    <div style="
        background-color: #000000;
        color: white;
        padding: 12px;
        border-radius: 10px;
        font-weight: bold;
    ">
        Welcome {st.session_state.get('user_name', 'User')}! 🍔
    </div>
    """,
    unsafe_allow_html=True
)

if st.sidebar.button("Logout", use_container_width=True):
    st.session_state.logged_in = False
    st.session_state.user_name = ""
    st.session_state.auth_page = "Login"
    st.rerun()

# DASHBOARD HEADER

st.title("🍽️ Twiggy Genie")
st.subheader("Delicious food, delivered with love!")
st.markdown("---")

# DASHBOARD MODULES

tab1, tab2, tab3, tab4 = st.tabs([
    "🔍 Search Restaurants",
    "🥗 Food Preferences",
    "📦 Track Order",
    "📋 Order History"
])

# TAB 1 - SEARCH RESTAURANTS AND PLACE ORDER

with tab1:

    st.header("Search Restaurants")

    city = st.text_input(
        "Enter city",
        placeholder="Example: Hyderabad"
    )

    cuisine = st.text_input(
        "Enter cuisine",
        placeholder="Example: Indian"
    )

    if st.button("Search Restaurants"):
        results = server.search_restaurants(city, cuisine)
        st.session_state["restaurants"] = results

    restaurants_found = st.session_state.get("restaurants", [])

    if restaurants_found:

        st.success(f"Found {len(restaurants_found)} restaurants")

        restaurant_names = {
            f"{r['name']} (ID: {r['id']})": r
            for r in restaurants_found
        }

        selected_name = st.selectbox(
            "Choose a restaurant",
            list(restaurant_names.keys())
        )

        selected_restaurant = restaurant_names[selected_name]
        restaurant_id = selected_restaurant["id"]

        # Restaurant Menu

        st.header("Restaurant Menu")

        menu = server.get_restaurant_menu(restaurant_id)

        if menu:

            dish_options = {
                f"{d['name']} - ₹{d['price']}": d
                for d in menu
            }

            selected_dish_name = st.selectbox(
                "Choose a dish",
                list(dish_options.keys())
            )

            selected_dish = dish_options[selected_dish_name]

            quantity = st.number_input(
                "Quantity",
                min_value=1,
                max_value=10,
                value=1
            )

            st.write(f"Vegetarian type: {selected_dish['veg_type']}")
            st.write(f"Spice level: {selected_dish['spice_level']}")
            st.write(f"Price: ₹{selected_dish['price']}")

            # Place Order

            st.header("Place Order")

            if st.button("Place Order"):

                safety = server.check_restaurant_safety(restaurant_id)

                if safety["safe"]:

                    result = server.place_order(
                        restaurant_id,
                        selected_dish["id"],
                        quantity
                    )

                    if result["success"]:

                        st.session_state["last_order"] = result

                        st.success(
                            "🎉 Your order has been placed successfully!"
                        )

                        st.subheader("📦 Order Details")

                        st.write("**Order ID:**", result.get("order_id"))
                        st.write("**Restaurant:**", result.get("restaurant"))
                        st.write("**Dish:**", result.get("dish"))
                        st.write("**Status:**", result.get("status"))
                        st.write(
                            "**Estimated Time:**",
                            f"{result.get('eta_minutes')} minutes"
                        )

                    else:
                        st.error(result["message"])

                else:
                    st.error(safety["message"])

        else:
            st.warning("No dishes found for this restaurant.")

    elif "restaurants" in st.session_state:
        st.warning("No restaurants found. Try another search.")

    # Search Restaurants by Price Range

    st.divider()

    st.header("Search Restaurants by Price Range")

    price_choice = st.selectbox(
        "Select Restaurant Price Range",
        ["Budget", "Medium", "Premium"],
        key="restaurant_price_range"
    )

    price_mapping = {
        "Budget": 1,
        "Medium": 2,
        "Premium": 3
    }

    if st.button("Find Restaurants by Price Range"):

        price_results = [
            r for r in server.restaurants
            if r.get("price_band") == price_mapping[price_choice]
        ]

        st.success(f"Found {len(price_results)} restaurants")

        for restaurant in price_results:

            st.write(
                f"{restaurant['name']} - "
                f"{restaurant['city']} - "
                f"Price Band: {restaurant.get('price_band')}"
            )

# TAB 2 - FOOD PREFERENCES

with tab2:

    st.header("Food Preferences")

    veg_options = ["All"] + sorted({
        str(d.get("veg_type", ""))
        for d in server.dishes
        if d.get("veg_type")
    })

    spice_options = ["All"] + sorted({
        str(d.get("spice_level", ""))
        for d in server.dishes
        if d.get("spice_level")
    })

    allergen_options = ["None"] + sorted({
        str(a)
        for d in server.dishes
        for a in d.get("allergens", [])
    })

    veg_choice = st.selectbox("Food Type", veg_options)
    jain_choice = st.checkbox("Jain-friendly only")
    spice_choice = st.selectbox("Spice Level", spice_options)
    allergen_choice = st.selectbox("Exclude Allergen", allergen_options)

    if st.button("Apply Food Filters"):

        filtered_dishes = server.filter_dishes(
            veg_type="" if veg_choice == "All" else veg_choice,
            jain_friendly=jain_choice,
            spice_level="" if spice_choice == "All" else spice_choice,
            allergen="" if allergen_choice == "None" else allergen_choice
        )

        st.success(f"Found {len(filtered_dishes)} matching dishes")

        for dish in filtered_dishes[:20]:

            st.write(
                f"{dish['name']} - ₹{dish['price']} "
                f"| {dish['veg_type']} "
                f"| Spice: {dish['spice_level']}"
            )

# TAB 3 - TRACK ORDER

with tab3:

    st.header("Track Your Order")

    order_id = st.text_input("Enter your Order ID")

    if st.button("Track Order"):

        tracking = server.track_order(order_id)

        if tracking["success"]:

            st.success("✅ Order tracking successful!")

            st.subheader("📦 Your Order Details")

            st.write("**Order ID:**", tracking.get("order_id"))
            st.write("**Restaurant:**", tracking.get("restaurant"))
            st.write("**Dish:**", tracking.get("dish"))
            st.write("**Status:**", tracking.get("status"))

            st.write(
                "**Estimated Time:**",
                f"{tracking.get('eta_minutes')} minutes"
            )

        else:
            st.error(tracking["message"])

# TAB 4 - ORDER HISTORY

with tab4:

    st.header("Order History")

    if server.orders:

        st.success(f"Total Orders: {len(server.orders)}")

        for order_id, order in server.orders.items():

            st.subheader(f"📦 Order ID: {order_id}")

            st.write("**Restaurant:**", order.get("restaurant", "N/A"))
            st.write("**Dish:**", order.get("dish", "N/A"))
            st.write("**Quantity:**", order.get("quantity", "N/A"))

            st.write(
                "**Total Price:**",
                f"₹{order.get('total_price', 'N/A')}"
            )

            st.write("**Status:**", order.get("status", "N/A"))

            st.write(
                "**Estimated Time:**",
                f"{order.get('eta_minutes', 'N/A')} minutes"
            )

            st.divider()

    else:
        st.info("No orders found yet. Place an order first.")