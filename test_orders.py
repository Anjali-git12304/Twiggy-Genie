import sys

sys.path.insert(0, "twiggy_genie_v1")
import server

passed = 0
failed = 0

restaurants = server.search_restaurants()

for restaurant in restaurants[:25]:
    dish = next(
        (
            d for d in server.dishes
            if d["restaurant_id"] == restaurant["id"]
        ),
        None
    )

    if dish:
        result = server.place_order(
            restaurant["id"],
            dish["id"],
            1
        )

        if result["success"]:
            tracking = server.track_order(result["order_id"])

            if tracking["success"]:
                passed += 1
            else:
                failed += 1
        else:
            failed += 1
    else:
        failed += 1

print("TESTED:", passed + failed)
print("PASSED:", passed)
print("FAILED:", failed)