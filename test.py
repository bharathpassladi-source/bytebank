import json
import os
import hashlib
from datetime import datetime

# ---------------------- FILE SETUP ---------------------- #
DATA_FILE = "bytebank.json"

def init_file():
    """Create file if missing or corrupted"""
    if not os.path.exists(DATA_FILE):
        reset_file()
        return

    try:
        with open(DATA_FILE, "r") as f:
            json.load(f)
    except:
        print("⚠️ JSON corrupted — resetting file...")
        reset_file()

def reset_file():
    """Reset to default structure"""
    with open(DATA_FILE, "w") as f:
        json.dump({"users": {}, "transactions": []}, f, indent=4)

def load_data():
    """Safe loading"""
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except:
        reset_file()
        return load_data()

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

# ---------------------- HELPER FUNCTIONS ---------------------- #
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# ---------------------- AUTH SYSTEM ---------------------- #
def register_user():
    print("\n=== Register New Account ===")
    username = input("Enter username: ").strip().lower()
    password = input("Enter password: ").strip()
    confirm = input("Confirm password: ").strip()

    if password != confirm:
        print("❌ Passwords do not match!")
        return

    data = load_data()

    if username in data["users"]:
        print("⚠️ Username already exists!")
        return

    data["users"][username] = hash_password(password)
    save_data(data)
    print("✅ Registration successful!")

def login_user():
    print("\n=== Login ===")
    username = input("Enter username: ").strip().lower()
    password = input("Enter password: ").strip()

    data = load_data()

    if username not in data["users"]:
        print("❌ User not found!")
        return

    if data["users"][username] != hash_password(password):
        print("❌ Incorrect password!")
        return

    print(f"✅ Welcome, {username}!")
    dashboard(username)

# ---------------------- DASHBOARD ---------------------- #
def dashboard(username):
    while True:
        print(f"""
=========== ByteBank Dashboard ({username}) ===========
1. Add Transaction
2. View All Transactions
3. Delete Transaction
4. Summary
5. Logout
""")

        choice = input("Choose option: ")

        if choice == "1":
            add_transaction(username)
        elif choice == "2":
            view_transactions(username)
        elif choice == "3":
            delete_transaction(username)
        elif choice == "4":
            summary(username)
        elif choice == "5":
            print("👋 Logged out!")
            break
        else:
            print("❌ Invalid choice!")

# ---------------------- TRANSACTIONS ---------------------- #
def add_transaction(username):
    category = input("Category (Food, Rent, etc.): ").capitalize()
    try:
        amount = float(input("Amount: "))
    except:
        print("❌ Invalid amount!")
        return

    ttype = input("(E)xpense or (I)ncome? ").upper()
    if ttype not in ["E", "I"]:
        print("❌ Invalid type!")
        return

    ttype_name = "Expense" if ttype == "E" else "Income"

    data = load_data()

    transaction = {
        "id": len(data["transactions"]) + 1,
        "username": username,
        "category": category,
        "amount": amount,
        "type": ttype_name,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    data["transactions"].append(transaction)
    save_data(data)

    print(f"✅ {ttype_name} of ₹{amount} added!")

def view_transactions(username):
    print("\n=== Transactions ===")
    data = load_data()

    user_txns = [t for t in data["transactions"] if t["username"] == username]

    if not user_txns:
        print("⚠️ No transactions!")
        return

    for t in user_txns:
        print(f"ID:{t['id']} | {t['date']} | {t['type']} | ₹{t['amount']} | {t['category']}")

def delete_transaction(username):
    view_transactions(username)

    try:
        tid = int(input("Enter Transaction ID to delete: "))
    except:
        print("❌ Invalid ID!")
        return

    data = load_data()

    new_txns = [t for t in data["transactions"] if not (t["id"] == tid and t["username"] == username)]

    if len(new_txns) == len(data["transactions"]):
        print("⚠️ Transaction not found!")
        return

    data["transactions"] = new_txns
    save_data(data)
    print("🗑️ Deleted successfully!")

def summary(username):
    data = load_data()

    income = sum(t["amount"] for t in data["transactions"] if t["username"] == username and t["type"] == "Income")
    expense = sum(t["amount"] for t in data["transactions"] if t["username"] == username and t["type"] == "Expense")

    balance = income - expense

    print("\n=== Summary ===")
    print(f"💵 Total Income : ₹{income}")
    print(f"💸 Total Expense: ₹{expense}")
    print(f"🧮 Balance      : ₹{balance}")

# ---------------------- MAIN ---------------------- #
def main():
    init_file()

    while True:
        print("""
========= BYTEBANK (JSON VERSION) =========
1. Login
2. Register
3. Exit
""")
        choice = input("Choose: ")

        if choice == "1":
            login_user()
        elif choice == "2":
            register_user()
        elif choice == "3":
            print("👋 Exiting...")
            break
        else:
            print("❌ Invalid choice!")

if __name__ == "__main__":
    main()
