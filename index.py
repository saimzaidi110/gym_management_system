# ==============================
# Terminal Gym Management System
# Roles: Admin, Trainer, User
# ==============================

import sys

# ---------- Data ----------

admins = {
    "saimzaidi": {"password": "syedzaidi"}   # default single admin
}

trainers = {}   # trainers will be registered
users = {}      # users will be registered

# Accessories / products
products = [
    {"id": 1, "name": "Equipment set", "price": 8000},
    {"id": 2, "name": "Treadmill usage (per month)", "price": 2500},
    {"id": 3, "name": "Protein", "price": 3500},
    {"id": 4, "name": "Water bottle", "price": 500},
    {"id": 5, "name": "Gym dress", "price": 2000},
]

# Membership plans
plans = [
    {"id": 1, "name": "6 month (without machines/trainer)", "price": 6000},
    {"id": 2, "name": "6 month (with machines)", "price": 9000},
    {"id": 3, "name": "6 month (with trainer)", "price": 11000},
    {"id": 4, "name": "6 month (with trainer & machines)", "price": 13000},
    {"id": 5, "name": "1 year (without machines/trainer)", "price": 10000},
    {"id": 6, "name": "1 year (with machines)", "price": 15000},
    {"id": 7, "name": "1 year (with trainer)", "price": 18000},
    {"id": 8, "name": "1 year (with trainer & machines)", "price": 22000},
]

# Trainer notes (simple text per user)
trainer_notes = {}  # key: username, value: list of notes strings

# ---------- Helper functions ----------

def clear():
    print("\n" * 3)

def pause():
    input("Press Enter to continue...")

def print_table(rows, headers):
    col_widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            col_widths[i] = max(col_widths[i], len(str(cell)))
    line = "+".join("-" * (w + 2) for w in col_widths)
    print(line)
    print("| " + " | ".join(h.ljust(col_widths[i]) for i, h in enumerate(headers)) + " |")
    print(line)
    for row in rows:
        print("| " + " | ".join(str(cell).ljust(col_widths[i]) for i, cell in enumerate(row)) + " |")
    print(line)

# ---------- Registration ----------

def register_user():
    clear()
    print("=== User Registration ===")
    username = input("Choose username: ").strip()

    if username in users or username in trainers or username in admins:
        print("Username already taken.")
        pause()
        return

    password = input("Choose password: ").strip()
    name = input("Full name: ").strip()

    users[username] = {
        "password": password,
        "name": name,
        "trainer": None,
        "plan": None,
        "purchases": []
    }

    print("User registered successfully, you can login now.")
    pause()

def register_trainer():
    clear()
    print("=== Trainer Registration ===")
    username = input("Choose trainer username: ").strip()
    if username in users or username in trainers or username in admins:
        print("Username already taken.")
        pause()
        return
    password = input("Choose password: ").strip()
    name = input("Full name: ").strip()
    trainers[username] = {
        "password": password,
        "name": name,
        "users": []
    }
    print("Trainer registered successfully.")
    pause()

# ---------- Authentication ----------

def login():
    clear()
    print("=== Login ===")
    role = input("Login as (admin/trainer/user): ").strip().lower()
    username = input("Username: ").strip()
    password = input("Password: ").strip()

    if role == "admin" and username in admins and admins[username]["password"] == password:
        admin_menu(username)
    elif role == "trainer" and username in trainers and trainers[username]["password"] == password:
        trainer_menu(username)
    elif role == "user" and username in users and users[username]["password"] == password:
        user_menu(username)
    else:
        print("Invalid role/username/password.")
        pause()

# ---------- Admin features ----------

def admin_menu(username):
    while True:
        clear()
        print(f"=== Admin Panel ({username}) ===")
        print("1. Manage trainers")
        print("2. Manage users")
        print("3. View membership plans")
        print("4. View all purchases")
        print("5. Logout")
        choice = input("Enter choice: ").strip()

        if choice == "1":
            admin_manage_trainers()
        elif choice == "2":
            admin_manage_users()
        elif choice == "3":
            admin_view_plans()
        elif choice == "4":
            admin_view_purchases()
        elif choice == "5":
            break
        else:
            print("Invalid choice.")
            pause()

def admin_manage_trainers():
    while True:
        clear()
        print("=== Manage Trainers ===")
        print("1. View trainers")
        print("2. Add trainer")
        print("3. Delete trainer")
        print("4. Back")
        choice = input("Enter choice: ").strip()

        if choice == "1":
            if not trainers:
                print("No trainers found.")
            else:
                rows = []
                for uname, t in trainers.items():
                    rows.append([uname, t["name"], len(t["users"])])
                print_table(rows, ["Username", "Name", "Total Users"])
            pause()
        elif choice == "2":
            uname = input("Trainer username: ").strip()
            if uname in trainers or uname in admins or uname in users:
                print("Username already exists.")
                pause()
                continue
            pwd = input("Password: ").strip()
            name = input("Name: ").strip()
            trainers[uname] = {"password": pwd, "name": name, "users": []}
            print("Trainer added.")
            pause()
        elif choice == "3":
            uname = input("Trainer username to delete: ").strip()
            if uname in trainers:
                del trainers[uname]
                print("Deleted.")
            else:
                print("Trainer not found.")
            pause()
        elif choice == "4":
            break
        else:
            print("Invalid choice.")
            pause()

def admin_manage_users():
    while True:
        clear()
        print("=== Manage Users ===")
        print("1. View users")
        print("2. Assign trainer to user")
        print("3. Delete user")
        print("4. Back")
        choice = input("Enter choice: ").strip()

        if choice == "1":
            if not users:
                print("No users found.")
            else:
                rows = []
                for uname, u in users.items():
                    trainer_name = u["trainer"] if u["trainer"] else "-"
                    plan_name = u["plan"]["name"] if u["plan"] else "-"
                    rows.append([uname, u["name"], trainer_name, plan_name])
                print_table(rows, ["Username", "Name", "Trainer", "Plan"])
            pause()
        elif choice == "2":
            uname = input("User username: ").strip()
            if uname not in users:
                print("User not found.")
                pause()
                continue
            tname = input("Assign which trainer username: ").strip()
            if tname not in trainers:
                print("Trainer not found.")
                pause()
                continue
            old_t = users[uname]["trainer"]
            if old_t and old_t in trainers and uname in trainers[old_t]["users"]:
                trainers[old_t]["users"].remove(uname)
            users[uname]["trainer"] = tname
            trainers[tname]["users"].append(uname)
            print("Trainer assigned.")
            pause()
        elif choice == "3":
            uname = input("User username to delete: ").strip()
            if uname in users:
                tname = users[uname]["trainer"]
                if tname and tname in trainers and uname in trainers[tname]["users"]:
                    trainers[tname]["users"].remove(uname)
                del users[uname]
                print("User deleted.")
            else:
                print("User not found.")
            pause()
        elif choice == "4":
            break
        else:
            print("Invalid choice.")
            pause()

def admin_view_plans():
    clear()
    print("=== Membership Plans ===")
    rows = [[p["id"], p["name"], p["price"]] for p in plans]
    print_table(rows, ["ID", "Name", "Price (PKR)"])
    pause()

def admin_view_purchases():
    clear()
    print("=== All Purchases ===")
    rows = []
    for uname, u in users.items():
        for p in u["purchases"]:
            rows.append([uname, p["name"], p["price"]])
    if rows:
        print_table(rows, ["User", "Product", "Price (PKR)"])
    else:
        print("No purchases yet.")
    pause()

# ---------- Trainer features ----------

def trainer_menu(username):
    while True:
        clear()
        print(f"=== Trainer Panel ({username}) ===")
        print("1. View my users")
        print("2. Add note for a user")
        print("3. View notes of a user")
        print("4. Logout")
        choice = input("Enter choice: ").strip()

        if choice == "1":
            t = trainers[username]
            if not t["users"]:
                print("No assigned users.")
            else:
                rows = []
                for uname in t["users"]:
                    if uname in users:
                        u = users[uname]
                        plan_name = u["plan"]["name"] if u["plan"] else "-"
                        rows.append([uname, u["name"], plan_name])
                if rows:
                    print_table(rows, ["Username", "Name", "Plan"])
                else:
                    print("No valid users.")
            pause()
        elif choice == "2":
            uname = input("User username: ").strip()
            if uname not in users or uname not in trainers[username]["users"]:
                print("This user is not assigned to you.")
                pause()
                continue
            note = input("Enter note/diet/workout plan line: ").strip()
            trainer_notes.setdefault(uname, []).append(f"{username}: {note}")
            print("Note added.")
            pause()
        elif choice == "3":
            uname = input("User username: ").strip()
            if uname not in users or uname not in trainers[username]["users"]:
                print("This user is not assigned to you.")
                pause()
                continue
            notes = trainer_notes.get(uname, [])
            print(f"Notes for {uname}:")
            if not notes:
                print("No notes yet.")
            else:
                for n in notes:
                    print("- " + n)
            pause()
        elif choice == "4":
            break
        else:
            print("Invalid choice.")
            pause()

# ---------- User features ----------

def user_menu(username):
    while True:
        clear()
        u = users[username]
        print(f"=== User Panel ({username}) ===")
        print(f"Name: {u['name']}")
        print(f"Trainer: {u['trainer'] if u['trainer'] else 'None'}")
        print(f"Plan: {u['plan']['name'] if u['plan'] else 'None'}")
        print("1. View plans & buy")
        print("2. Buy accessories")
        print("3. View my purchases")
        print("4. View my notes from trainer")
        print("5. Logout")
        choice = input("Enter choice: ").strip()

        if choice == "1":
            user_buy_plan(username)
        elif choice == "2":
            user_buy_product(username)
        elif choice == "3":
            user_view_purchases(username)
        elif choice == "4":
            user_view_notes(username)
        elif choice == "5":
            break
        else:
            print("Invalid choice.")
            pause()

def user_buy_plan(username):
    clear()
    print("=== Membership Plans ===")
    rows = [[p["id"], p["name"], p["price"]] for p in plans]
    print_table(rows, ["ID", "Name", "Price (PKR)"])
    try:
        pid = int(input("Enter plan ID to buy (0 to cancel): "))
    except ValueError:
        print("Invalid input.")
        pause()
        return
    if pid == 0:
        return
    for p in plans:
        if p["id"] == pid:
            users[username]["plan"] = p
            print("Plan purchased successfully.")
            pause()
            return
    print("Plan ID not found.")
    pause()

def user_buy_product(username):
    clear()
    print("=== Accessories & Products ===")
    rows = [[p["id"], p["name"], p["price"]] for p in products]
    print_table(rows, ["ID", "Name", "Price (PKR)"])
    try:
        pid = int(input("Enter product ID to buy (0 to cancel): "))
    except ValueError:
        print("Invalid input.")
        pause()
        return
    if pid == 0:
        return
    for p in products:
        if p["id"] == pid:
            users[username]["purchases"].append(p)
            print("Product purchased.")
            pause()
            return
    print("Product ID not found.")
    pause()

def user_view_purchases(username):
    clear()
    print("=== My Purchases ===")
    ups = users[username]["purchases"]
    if not ups:
        print("No purchases yet.")
    else:
        rows = [[i + 1, p["name"], p["price"]] for i, p in enumerate(ups)]
        print_table(rows, ["#", "Product", "Price (PKR)"])
    pause()

def user_view_notes(username):
    clear()
    print("=== My Trainer Notes ===")
    notes = trainer_notes.get(username, [])
    if not notes:
        print("No notes yet.")
    else:
        for n in notes:
            print("- " + n)
    pause()

# ---------- Main menu ----------

def main_menu():
    while True:
        clear()
        print("========= GYMNASIUM =========")
        print("1. Login")
        print("2. Register as User")
        print("3. Register as Trainer")
        print("4. Exit")
        choice = input("Enter choice: ").strip()

        if choice == "1":
            login()
        elif choice == "2":
            register_user()
        elif choice == "3":
            register_trainer()
        elif choice == "4":
            print("Goodbye!")
            sys.exit(0)
        else:
            print("Invalid choice.")
            pause()

if __name__ == "__main__":
    main_menu()
