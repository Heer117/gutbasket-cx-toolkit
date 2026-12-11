"""Generate realistic ~1,000 orders and ~30 tickets while preserving all sample rows."""

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"

SAMPLE_ORDERS = [
    ["DB10231", "9876500011", "Asha R", "2026-11-20T10:12:00", "shipped", "Delhivery", "DL883201", "560034", "Cold Brew 6-pack x1", "540"],
    ["DB10232", "9876500022", "Rohit K", "2026-11-21T14:40:00", "delivered", "BlueDart", "BD772110", "400050", "Beans 250g x2", "798"],
    ["DB10233", "9876500011", "Asha R", "2026-11-25T09:05:00", "packed", "", "", "560034", "Instant Coffee x3", "747"],
    ["DB10234", "9876500033", "Meera S", "2026-11-18T18:22:00", "returned", "Delhivery", "DL883355", "110017", "Cold Brew 6-pack x1", "540"],
]

SAMPLE_TICKETS = [
    ["T501", "9876500011", "2026-11-26T11:00:00", "whatsapp", "where is my order??", "open"],
    ["T502", "9876500033", "2026-11-26T12:30:00", "email", "I never got my coffee, refund please", "open"],
]

FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Diya", "Ananya", "Priya", "Rohan", "Kavya",
    "Siddharth", "Neha", "Vikram", "Sneha", "Arjun", "Pooja", "Karan", "Ishita",
    "Nikhil", "Tanvi", "Rahul", "Shreya",
]
LAST_INITIALS = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
PINCODES = ["560034", "400050", "110017", "500081", "600001", "411001", "380015", "700001", "302001", "560001"]
COURIERS = [("Delhivery", "DL"), ("BlueDart", "BD"), ("Xpressbees", "XB"), ("Shadowfax", "SF")]
PRODUCTS = [
    ("Cold Brew 6-pack x1", 540),
    ("Cold Brew 6-pack x2", 1080),
    ("Hazelnut Cold Brew 6-pack x1", 580),
    ("Beans 250g x1", 399),
    ("Beans 250g x2", 798),
    ("Ground Coffee 250g x1", 399),
    ("Instant Coffee x1", 249),
    ("Instant Coffee x3", 747),
]
STATUSES = ["packed", "shipped", "delivered", "returned"]
STATUS_WEIGHTS = [0.15, 0.25, 0.50, 0.10]

TICKET_MESSAGES = [
    "where is my order??",
    "Order hasn't arrived yet, please share tracking link",
    "It's been over a week, still showing in transit!",
    "Can you check when my cold brew will be delivered?",
    "Delivery boy didn't call and marked returned, please help",
    "Package says delivered but I haven't received it",
    "Need update on my order ASAP",
]
CHANNELS = ["whatsapp", "email", "instagram"]


def generate(seed: int = 42, target_orders: int = 1000) -> None:
    rng = random.Random(seed)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    now = datetime.now().replace(microsecond=0)

    # Create a pool of ~450 customers so many have repeat orders
    customers = []
    for i in range(450):
        phone = f"98{rng.randint(10000000, 99999999)}"
        name = f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_INITIALS)}"
        pincode = rng.choice(PINCODES)
        customers.append((phone, name, pincode))

    orders = list(SAMPLE_ORDERS)
    next_id = 10235
    awb_num = 884000

    while len(orders) < target_orders:
        phone, name, pincode = rng.choice(customers)
        days_ago = rng.randint(0, 28)
        created_dt = now - timedelta(
            days=days_ago,
            hours=rng.randint(0, 23),
            minutes=rng.randint(0, 59),
        )
        status = rng.choices(STATUSES, weights=STATUS_WEIGHTS, k=1)[0]
        if status == "packed":
            courier, awb = "", ""
        else:
            c_name, c_prefix = rng.choice(COURIERS)
            courier = c_name
            awb = f"{c_prefix}{awb_num}"
            awb_num += rng.randint(1, 7)

        items, total = rng.choice(PRODUCTS)
        orders.append([
            f"DB{next_id}",
            phone,
            name,
            created_dt.isoformat(timespec="seconds"),
            status,
            courier,
            awb,
            pincode,
            items,
            str(total),
        ])
        next_id += 1

    orders_path = DATA_DIR / "orders.csv"
    with open(orders_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["order_id", "customer_phone", "customer_name", "created_at", "status", "courier", "awb", "pincode", "items", "total"])
        writer.writerows(orders)

    # Generate tickets: preserve sample tickets, add multi-open-ticket cases and varied statuses
    tickets = list(SAMPLE_TICKETS)
    next_t_id = 503

    # Give Asha R (9876500011) a second open ticket to demonstrate the >1 open ticket flag
    tickets.append([
        f"T{next_t_id}",
        "9876500011",
        (now - timedelta(hours=5)).isoformat(timespec="seconds"),
        "email",
        "Following up again — please share my AWB for DB10231",
        "open",
    ])
    next_t_id += 1

    # Pick 18 orders from generated pool for additional tickets
    sampled_orders = rng.sample(orders[4:], 22)
    for idx, ord_row in enumerate(sampled_orders):
        phone = ord_row[1]
        ord_dt = datetime.fromisoformat(ord_row[3])
        t_dt = min(now, ord_dt + timedelta(days=rng.randint(1, 4), hours=rng.randint(1, 10)))
        t_status = "open" if idx < 16 else "closed"
        tickets.append([
            f"T{next_t_id}",
            phone,
            t_dt.isoformat(timespec="seconds"),
            rng.choice(CHANNELS),
            rng.choice(TICKET_MESSAGES),
            t_status,
        ])
        next_t_id += 1

        # Create 2 more customers with >1 open ticket
        if idx in (2, 5):
            tickets.append([
                f"T{next_t_id}",
                phone,
                (t_dt + timedelta(hours=3)).isoformat(timespec="seconds"),
                "whatsapp",
                "Still waiting for a reply on my previous message!",
                "open",
            ])
            next_t_id += 1

    tickets_path = DATA_DIR / "tickets.csv"
    with open(tickets_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["ticket_id", "customer_phone", "created_at", "channel", "message", "status"])
        writer.writerows(tickets)

    print(f"Generated {len(orders)} orders -> {orders_path}")
    print(f"Generated {len(tickets)} tickets -> {tickets_path}")


if __name__ == "__main__":
    generate()
