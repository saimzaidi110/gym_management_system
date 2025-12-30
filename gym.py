import json
import os
import hashlib
from datetime import datetime
from getpass import getpass

DATA_FILE = "gym_data.json"

# ---------------------------
# Helpers
# ---------------------------
def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def sha256(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def pause():
    input("\nPress Enter to continue...")

def clear():
    os.system("cls" if os.name == "nt" else "clear")

def load_data():
    if not os.path.exists(DATA_FILE):
        # Default data with an admin account
        default = {
            "users": [
                {
                    "id": "A1",
                    "role": "admin",
                    "name": "Admin",
                    "username": "admin",
                    "password_hash": sha256("admin123"),
                    "assigned_trainer_id": None,
                }
            ],
            "trainer_notes": [],  # {trainer_id, user_id, note, ts}
            "products": [
                {"id": "P1", "name": "Protein", "price": 25.0, "stock": 50},
                {"id": "P2", "name": "Water Bottle", "price": 5.0, "stock": 100},
                {"id": "P3", "name": "Gym Dress", "price": 15.0, "stock": 40},
                {"id": "P4", "name": "Equipments", "price": 0.0, "stock": 0},
                {"id": "P5", "name": "Machines (Treadmill etc.)", "price": 0.0, "stock": 0},
            ],
            "membership_plans": [
                {
                    "id": "M1",
                    "name": "6 Months",
                    "base_price": 120.0,
                    "options": {
                        "without_machines_and_trainer": 0.0,
                        "with_machines": 30.0,
                        "with_trainer": 50.0,
                        "with_trainer_and_machines": 70.0,
                    },
                },
                {
                    "id": "M2",
                    "name": "1 Year",
                    "base_price": 200.0,
                    "options": {
                        "without_machines_and_trainer": 0.0,
                        "with_machines": 50.0,
                        "with_trainer": 80.0,
                        "with_trainer_and_machines": 110.0,
                    },
                },
            ],
            "purchases": [],  # membership + product orders
            "counters": {"user": 1, "trainer": 1, "product": 5, "purchase": 0},
        }
        save_data(default)
        return default

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def next_id(data, kind_prefix: str, counter_key: str):
    data["counters"][counter_key] += 1
    return f"{kind_prefix}{data['counters'][counter_key]}"

def find_user_by_username(data, username: str):
    for u in data["users"]:
        if u["username"].lower() == username.lower():
            return u
    return None

def find_user_by_id(data, uid: str):
    for u in data["users"]:
        if u["id"] == uid:
            return u
    return None

def require_int(prompt, min_v=None, max_v=None):
    while True:
        try:
            v = int(input(prompt))
            if min_v is not None and v < min_v:
                print(f"Must be >= {min_v}")
                continue
            if max_v is not None and v > max_v:
                print(f"Must be <= {max_v}")
                continue
            return v
        except ValueError:
            print("Enter a valid number.")

def require_float(prompt, min_v=None):
    while True:
        try:
            v = float(input(prompt))
            if min_v is not None and v < min_v:
                print(f"Must be >= {min_v}")
                continue
            return v
        except ValueError:
            print("Enter a valid price.")

# ---------------------------
# Auth
# ---------------------------
def register(data):
    clear()
    print("=== Register (User / Trainer) ===")
    role = input("Role (user/trainer): ").strip().lower()
    if role not in ("user", "trainer"):
        print("Only 'user' or 'trainer' can register.")
        pause()
        return None

    name = input("Full name: ").strip()
    username = input("Username: ").strip()
    if not username:
        print("Username required.")
        pause()
        return None
    if find_user_by_username(data, username):
        print("Username already exists.")
        pause()
        return None

    pw = getpass("Password: ").strip()
    pw2 = getpass("Confirm password: ").strip()
    if pw != pw2 or not pw:
        print("Password mismatch or empty.")
        pause()
        return None

    if role == "user":
        uid = next_id(data, "U", "user")
        assigned = None  # admin can assign later
    else:
        uid = next_id(data, "T", "trainer")
        assigned = None

    user = {
        "id": uid,
        "role": role,
        "name": name,
        "username": username,
        "password_hash": sha256(pw),
        "assigned_trainer_id": assigned,  # for users only
    }
    data["users"].append(user)
    save_data(data)
    print(f"\nRegistered successfully! Your ID: {uid}")
    pause()
    return None

def login(data):
    clear()
    print("=== Login ===")
    username = input("Username: ").strip()
    pw = getpass("Password: ").strip()
    u = find_user_by_username(data, username)
    if not u or u["password_hash"] != sha256(pw):
        print("Invalid username/password.")
        pause()
        return None
    return u

# ---------------------------
# Admin Features
# ---------------------------
def admin_menu(data, me):
    while True:
        clear()
        print(f"=== ADMIN PANEL ({me['name']}) ===")
        print("1) View all accounts")
        print("2) Assign trainer to user")
        print("3) Manage membership plans")
        print("4) Manage products")
        print("5) View all purchases")
        print("0) Logout")

        ch = input("Choose: ").strip()
        if ch == "1":
            admin_view_accounts(data)
        elif ch == "2":
            admin_assign_trainer(data)
        elif ch == "3":
            admin_manage_memberships(data)
        elif ch == "4":
            admin_manage_products(data)
        elif ch == "5":
            admin_view_purchases(data)
        elif ch == "0":
            return
        else:
            print("Invalid choice.")
            pause()

def admin_view_accounts(data):
    clear()
    print("=== All Accounts ===\n")
    for u in data["users"]:
        extra = ""
        if u["role"] == "user":
            extra = f" | trainer={u['assigned_trainer_id']}"
        print(f"{u['id']} | {u['role']:7} | {u['name']} | @{u['username']}{extra}")
    pause()

def admin_assign_trainer(data):
    clear()
    print("=== Assign Trainer to User ===")
    trainers = [u for u in data["users"] if u["role"] == "trainer"]
    users = [u for u in data["users"] if u["role"] == "user"]

    if not trainers:
        print("No trainers registered yet.")
        pause()
        return
    if not users:
        print("No users registered yet.")
        pause()
        return

    print("\nTrainers:")
    for t in trainers:
        print(f"  {t['id']} - {t['name']} (@{t['username']})")

    print("\nUsers:")
    for u in users:
        print(f"  {u['id']} - {u['name']} (@{u['username']}) current trainer={u['assigned_trainer_id']}")

    user_id = input("\nEnter User ID: ").strip()
    trainer_id = input("Enter Trainer ID: ").strip()

    user = find_user_by_id(data, user_id)
    trainer = find_user_by_id(data, trainer_id)

    if not user or user["role"] != "user":
        print("Invalid user id.")
        pause()
        return
    if not trainer or trainer["role"] != "trainer":
        print("Invalid trainer id.")
        pause()
        return

    user["assigned_trainer_id"] = trainer_id
    save_data(data)
    print("Assigned successfully.")
    pause()

def admin_manage_memberships(data):
    while True:
        clear()
        print("=== Membership Plans ===\n")
        for m in data["membership_plans"]:
            print(f"{m['id']} | {m['name']} | base ${m['base_price']:.2f}")
            for k, v in m["options"].items():
                print(f"   - {k}: +${v:.2f}")
        print("\n1) Add plan")
        print("2) Edit plan prices")
        print("0) Back")

        ch = input("Choose: ").strip()
        if ch == "1":
            admin_add_membership(data)
        elif ch == "2":
            admin_edit_membership(data)
        elif ch == "0":
            return
        else:
            print("Invalid choice.")
            pause()

def admin_add_membership(data):
    clear()
    print("=== Add Membership Plan ===")
    name = input("Plan name (e.g., 6 Months): ").strip()
    base = require_float("Base price: ", min_v=0)

    options = {}
    print("\nEnter option add-ons (extra fees):")
    options["without_machines_and_trainer"] = require_float("without_machines_and_trainer (+): ", min_v=0)
    options["with_machines"] = require_float("with_machines (+): ", min_v=0)
    options["with_trainer"] = require_float("with_trainer (+): ", min_v=0)
    options["with_trainer_and_machines"] = require_float("with_trainer_and_machines (+): ", min_v=0)

    mid = f"M{len(data['membership_plans']) + 1}"
    data["membership_plans"].append({"id": mid, "name": name, "base_price": base, "options": options})
    save_data(data)
    print("Added.")
    pause()

def admin_edit_membership(data):
    clear()
    print("=== Edit Membership Plan ===")
    mid = input("Enter Plan ID (e.g., M1): ").strip()
    plan = next((p for p in data["membership_plans"] if p["id"] == mid), None)
    if not plan:
        print("Plan not found.")
        pause()
        return

    print(f"\nEditing {plan['id']} - {plan['name']}")
    plan["base_price"] = require_float(f"Base price (current {plan['base_price']}): ", min_v=0)

    for k in list(plan["options"].keys()):
        plan["options"][k] = require_float(f"{k} add-on (current {plan['options'][k]}): ", min_v=0)

    save_data(data)
    print("Updated.")
    pause()

def admin_manage_products(data):
    while True:
        clear()
        print("=== Products ===\n")
        for p in data["products"]:
            print(f"{p['id']} | {p['name']:<25} | ${p['price']:.2f} | stock={p['stock']}")
        print("\n1) Add product")
        print("2) Edit product")
        print("0) Back")
        ch = input("Choose: ").strip()

        if ch == "1":
            admin_add_product(data)
        elif ch == "2":
            admin_edit_product(data)
        elif ch == "0":
            return
        else:
            print("Invalid choice.")
            pause()

def admin_add_product(data):
    clear()
    print("=== Add Product ===")
    name = input("Name: ").strip()
    price = require_float("Price: ", min_v=0)
    stock = require_int("Stock qty: ", min_v=0)
    pid = next_id(data, "P", "product")
    data["products"].append({"id": pid, "name": name, "price": price, "stock": stock})
    save_data(data)
    print("Added.")
    pause()

def admin_edit_product(data):
    clear()
    print("=== Edit Product ===")
    pid = input("Enter Product ID: ").strip()
    p = next((x for x in data["products"] if x["id"] == pid), None)
    if not p:
        print("Product not found.")
        pause()
        return
    print(f"\nEditing {p['id']} - {p['name']}")
    p["name"] = input(f"Name (current {p['name']}): ").strip() or p["name"]
    p["price"] = require_float(f"Price (current {p['price']}): ", min_v=0)
    p["stock"] = require_int(f"Stock (current {p['stock']}): ", min_v=0)
    save_data(data)
    print("Updated.")
    pause()

def admin_view_purchases(data):
    clear()
    print("=== All Purchases ===\n")
    if not data["purchases"]:
        print("No purchases yet.")
        pause()
        return

    for pur in data["purchases"]:
        print(f"- {pur['id']} | {pur['type']} | user={pur['user_id']} | total=${pur['total']:.2f} | {pur['ts']}")
        if pur["type"] == "membership":
            print(f"   plan={pur['plan_name']} option={pur['option_key']}")
        else:
            print(f"   product={pur['product_name']} qty={pur['qty']}")
    pause()

# ---------------------------
# Trainer Features
# ---------------------------
def trainer_menu(data, me):
    while True:
        clear()
        print(f"=== TRAINER PANEL ({me['name']}) ===")
        print("1) View my users")
        print("2) Add note for a user")
        print("3) View my notes")
        print("0) Logout")
        ch = input("Choose: ").strip()

        if ch == "1":
            trainer_view_users(data, me)
        elif ch == "2":
            trainer_add_note(data, me)
        elif ch == "3":
            trainer_view_notes(data, me)
        elif ch == "0":
            return
        else:
            print("Invalid choice.")
            pause()

def trainer_view_users(data, me):
    clear()
    print("=== My Users ===\n")
    users = [u for u in data["users"] if u["role"] == "user" and u.get("assigned_trainer_id") == me["id"]]
    if not users:
        print("No users assigned to you yet.")
    else:
        for u in users:
            print(f"{u['id']} | {u['name']} (@{u['username']})")
    pause()

def trainer_add_note(data, me):
    clear()
    print("=== Add Note ===")
    users = [u for u in data["users"] if u["role"] == "user" and u.get("assigned_trainer_id") == me["id"]]
    if not users:
        print("No users assigned to you.")
        pause()
        return

    for u in users:
        print(f"{u['id']} - {u['name']}")
    uid = input("Enter user ID: ").strip()
    target = next((u for u in users if u["id"] == uid), None)
    if not target:
        print("That user is not assigned to you.")
        pause()
        return

    note = input("Write note: ").strip()
    if not note:
        print("Empty note not saved.")
        pause()
        return

    data["trainer_notes"].append({"trainer_id": me["id"], "user_id": uid, "note": note, "ts": now()})
    save_data(data)
    print("Note saved.")
    pause()

def trainer_view_notes(data, me):
    clear()
    print("=== My Notes ===\n")
    notes = [n for n in data["trainer_notes"] if n["trainer_id"] == me["id"]]
    if not notes:
        print("No notes yet.")
    else:
        for n in notes:
            user = find_user_by_id(data, n["user_id"])
            uname = user["name"] if user else n["user_id"]
            print(f"- [{n['ts']}] {uname}: {n['note']}")
    pause()

# ---------------------------
# User Features
# ---------------------------
def user_menu(data, me):
    while True:
        clear()
        print(f"=== USER PANEL ({me['name']}) ===")
        print("1) Buy membership")
        print("2) Buy product")
        print("3) View my purchases")
        print("4) View my trainer + notes")
        print("0) Logout")

        ch = input("Choose: ").strip()
        if ch == "1":
            user_buy_membership(data, me)
        elif ch == "2":
            user_buy_product(data, me)
        elif ch == "3":
            user_view_purchases(data, me)
        elif ch == "4":
            user_view_trainer_and_notes(data, me)
        elif ch == "0":
            return
        else:
            print("Invalid choice.")
            pause()

def user_buy_membership(data, me):
    clear()
    print("=== Buy Membership ===\n")
    for i, plan in enumerate(data["membership_plans"], start=1):
        print(f"{i}) {plan['name']} (base ${plan['base_price']:.2f})")

    idx = require_int("\nSelect plan number: ", min_v=1, max_v=len(data["membership_plans"]))
    plan = data["membership_plans"][idx - 1]

    option_keys = list(plan["options"].keys())
    print("\nOptions (extra fee):")
    for i, k in enumerate(option_keys, start=1):
        print(f"{i}) {k} (+${plan['options'][k]:.2f})")

    oidx = require_int("\nSelect option number: ", min_v=1, max_v=len(option_keys))
    option_key = option_keys[oidx - 1]

    total = plan["base_price"] + plan["options"][option_key]

    data["counters"]["purchase"] += 1
    pur_id = f"BUY{data['counters']['purchase']}"

    data["purchases"].append({
        "id": pur_id,
        "type": "membership",
        "user_id": me["id"],
        "plan_id": plan["id"],
        "plan_name": plan["name"],
        "option_key": option_key,
        "total": float(total),
        "ts": now(),
    })
    save_data(data)

    print(f"\nMembership purchased! Total = ${total:.2f}")
    pause()

def user_buy_product(data, me):
    clear()
    print("=== Buy Product ===\n")
    purchasable = [p for p in data["products"] if p["price"] > 0]
    if not purchasable:
        print("No purchasable products configured.")
        pause()
        return

    for i, p in enumerate(purchasable, start=1):
        print(f"{i}) {p['name']} | ${p['price']:.2f} | stock={p['stock']}")

    idx = require_int("\nSelect product number: ", min_v=1, max_v=len(purchasable))
    p = purchasable[idx - 1]

    if p["stock"] <= 0:
        print("Out of stock.")
        pause()
        return

    qty = require_int("Quantity: ", min_v=1, max_v=p["stock"])
    total = p["price"] * qty

    p["stock"] -= qty

    data["counters"]["purchase"] += 1
    pur_id = f"BUY{data['counters']['purchase']}"

    data["purchases"].append({
        "id": pur_id,
        "type": "product",
        "user_id": me["id"],
        "product_id": p["id"],
        "product_name": p["name"],
        "qty": qty,
        "total": float(total),
        "ts": now(),
    })
    save_data(data)

    print(f"\nPurchased {qty} x {p['name']} | Total = ${total:.2f}")
    pause()

def user_view_purchases(data, me):
    clear()
    print("=== My Purchases ===\n")
    mine = [p for p in data["purchases"] if p["user_id"] == me["id"]]
    if not mine:
        print("No purchases yet.")
        pause()
        return
    for p in mine:
        print(f"- {p['id']} | {p['type']} | total=${p['total']:.2f} | {p['ts']}")
        if p["type"] == "membership":
            print(f"   plan={p['plan_name']} option={p['option_key']}")
        else:
            print(f"   product={p['product_name']} qty={p['qty']}")
    pause()

def user_view_trainer_and_notes(data, me):
    clear()
    print("=== My Trainer & Notes ===\n")
    tid = me.get("assigned_trainer_id")
    if not tid:
        print("No trainer assigned yet. (Admin will assign.)")
        pause()
        return

    trainer = find_user_by_id(data, tid)
    if trainer:
        print(f"Trainer: {trainer['name']} (@{trainer['username']}) [{trainer['id']}]")
    else:
        print(f"Trainer ID: {tid}")

    print("\nNotes:")
    notes = [n for n in data["trainer_notes"] if n["user_id"] == me["id"]]
    if not notes:
        print("No notes yet.")
    else:
        for n in notes:
            t = find_user_by_id(data, n["trainer_id"])
            tname = t["name"] if t else n["trainer_id"]
            print(f"- [{n['ts']}] {tname}: {n['note']}")
    pause()

# ---------------------------
# Main
# ---------------------------
def main():
    data = load_data()

    while True:
        clear()
        print("====== GYM TERMINAL SYSTEM ======")
        print("1) Login")
        print("2) Register (user/trainer)")
        print("3) Help (default admin)")
        print("0) Exit")

        ch = input("Choose: ").strip()
        if ch == "1":
            user = login(data)
            if not user:
                continue
            # reload latest data to avoid conflicts
            data = load_data()
            user = find_user_by_id(data, user["id"])

            if user["role"] == "admin":
                admin_menu(data, user)
            elif user["role"] == "trainer":
                trainer_menu(data, user)
            else:
                user_menu(data, user)

            # refresh after changes
            data = load_data()

        elif ch == "2":
            register(data)
            data = load_data()

        elif ch == "3":
            clear()
            print("Default Admin Login:")
            print("  username: admin")
            print("  password: admin123")
            print("\nAfter login as admin, you can assign trainers to users.")
            pause()

        elif ch == "0":
            print("Goodbye!")
            break
        else:
            print("Invalid choice.")
            pause()

if __name__ == "__main__":
    main()
