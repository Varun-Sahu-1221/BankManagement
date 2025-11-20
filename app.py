import streamlit as st
from pathlib import Path
import json
import random
import string

# --- Backend Logic (Refactored Bank Class) ---
class Bank:
    database = "database.json"
    
    def __init__(self):
        self.load_data()

    def load_data(self):
        """Loads data from the JSON file."""
        try:
            if Path(self.database).exists():
                with open(self.database) as fs:
                    self.data = json.loads(fs.read())
            else:
                self.data = []
        except Exception as err:
            st.error(f"An error occurred loading database: {err}")
            self.data = []

    def _update_db(self):
        """Writes current data state to JSON file."""
        with open(self.database, "w") as fs:
            fs.write(json.dumps(self.data))

    @staticmethod
    def _generate_account_no():
        """Generates a random account number."""
        alpha = random.choices(string.ascii_letters, k=5)
        digits = random.choices(string.digits, k=4)
        id_list = alpha + digits
        random.shuffle(id_list)
        return "".join(id_list)

    def create_account(self, name, email, phone, pin):
        """Creates a new user dictionary and saves it."""
        # Validation
        if len(str(pin)) != 4:
            return False, "PIN must be 4 digits."
        if len(str(phone)) != 10:
            return False, "Phone number must be 10 digits."
        
        new_acc_no = self._generate_account_no()
        
        d = {
            "name": name,
            "email": email,
            "phone No.": int(phone),
            "pin": int(pin),
            "Account No.": new_acc_no,
            "balance": 0
        }
        
        self.data.append(d)
        self._update_db()
        return True, new_acc_no

    def get_user(self, acc_no, pin):
        """Helper to find a user."""
        # Convert pin to int for comparison as JSON stores numbers
        try:
            pin = int(pin)
        except:
            return None
            
        for user in self.data:
            if user["Account No."] == acc_no and user["pin"] == pin:
                return user
        return None

    def deposit(self, acc_no, pin, amount):
        user = self.get_user(acc_no, pin)
        if not user:
            return False, "User not found or wrong PIN."
        
        if amount <= 0:
            return False, "Invalid amount."
        if amount > 10000:
            return False, "Cannot deposit more than 10,000 at once."
        
        user['balance'] += amount
        self._update_db()
        return True, f"Amount credited. New Balance: {user['balance']}"

    def withdraw(self, acc_no, pin, amount):
        user = self.get_user(acc_no, pin)
        if not user:
            return False, "User not found or wrong PIN."

        if amount <= 0:
            return False, "Invalid amount."
        if amount > 10000:
            return False, "Cannot withdraw more than 10,000 at once."
        if user['balance'] < amount:
            return False, "Insufficient Balance."

        user['balance'] -= amount
        self._update_db()
        return True, f"Amount debited. Remaining Balance: {user['balance']}"

    def update_user_details(self, acc_no, pin, new_name, new_email, new_phone, new_pin):
        user = self.get_user(acc_no, pin)
        if not user:
            return False, "User not found."

        # Only update fields that are not empty
        if new_name: user['name'] = new_name
        if new_email: user['email'] = new_email
        if new_phone: user['phone No.'] = int(new_phone)
        if new_pin: user['pin'] = int(new_pin)

        self._update_db()
        return True, "Details updated successfully."

    def delete_account(self, acc_no, pin):
        user = self.get_user(acc_no, pin)
        if not user:
            return False, "User not found."
        
        self.data.remove(user)
        self._update_db()
        return True, "Account deleted successfully."

# --- Streamlit Frontend ---

def main():
    st.set_page_config(page_title="Python Bank", page_icon="🏦")
    st.title("🏦 Python Banking System")

    # Initialize Bank System
    bank = Bank()

    # Sidebar Menu
    menu = ["Home", "Create Account", "Deposit", "Withdraw", "Check Details", "Update Details", "Delete Account"]
    choice = st.sidebar.selectbox("Menu", menu)

    # --- 1. Home ---
    if choice == "Home":
        st.info("Welcome to the Python Bank. Please use the sidebar to navigate.")
        st.image("https://img.freepik.com/free-vector/bank-building-isolated-city-street_107791-16812.jpg?w=900", width=400)

    # --- 2. Create Account ---
    elif choice == "Create Account":
        st.header("Create New Account")
        with st.form("create_form"):
            name = st.text_input("Name")
            email = st.text_input("Email")
            phone = st.text_input("Phone Number (10 digits)")
            pin = st.text_input("Set 4-Digit PIN", type="password", max_chars=4)
            submit = st.form_submit_button("Create Account")
            
            if submit:
                if not name or not email or not phone or not pin:
                    st.warning("Please fill all fields")
                else:
                    success, msg = bank.create_account(name, email, phone, pin)
                    if success:
                        st.success(f"Account Created Successfully!")
                        st.balloons()
                        st.info(f"⚠️ Please save your Account Number: **{msg}**")
                    else:
                        st.error(msg)

    # --- 3. Deposit Money ---
    elif choice == "Deposit":
        st.header("Deposit Money")
        acc_no = st.text_input("Account Number")
        pin = st.text_input("PIN", type="password")
        amount = st.number_input("Amount to Deposit", min_value=0, step=100)
        
        if st.button("Deposit"):
            success, msg = bank.deposit(acc_no, pin, amount)
            if success:
                st.success(msg)
            else:
                st.error(msg)

    # --- 4. Withdraw Money ---
    elif choice == "Withdraw":
        st.header("Withdraw Money")
        acc_no = st.text_input("Account Number")
        pin = st.text_input("PIN", type="password")
        amount = st.number_input("Amount to Withdraw", min_value=0, step=100)
        
        if st.button("Withdraw"):
            success, msg = bank.withdraw(acc_no, pin, amount)
            if success:
                st.success(msg)
            else:
                st.error(msg)

    # --- 5. Check Details ---
    elif choice == "Check Details":
        st.header("Account Details")
        acc_no = st.text_input("Account Number")
        pin = st.text_input("PIN", type="password")
        
        if st.button("Fetch Details"):
            user = bank.get_user(acc_no, pin)
            if user:
                st.json(user)
            else:
                st.error("User not found or wrong PIN")

    # --- 6. Update Details ---
    elif choice == "Update Details":
        st.header("Update Information")
        st.caption("Enter credentials to identify account, then fill only fields you want to change.")
        
        col1, col2 = st.columns(2)
        with col1:
            acc_no = st.text_input("Account Number")
        with col2:
            pin = st.text_input("Current PIN", type="password")
            
        st.divider()
        
        new_name = st.text_input("New Name (Leave blank to keep current)")
        new_email = st.text_input("New Email (Leave blank to keep current)")
        new_phone = st.text_input("New Phone (Leave blank to keep current)")
        new_pin = st.text_input("New PIN (Leave blank to keep current)", max_chars=4)
        
        if st.button("Update Profile"):
            success, msg = bank.update_user_details(acc_no, pin, new_name, new_email, new_phone, new_pin)
            if success:
                st.success(msg)
            else:
                st.error(msg)

    # --- 7. Delete Account ---
    elif choice == "Delete Account":
        st.header("Delete Account")
        st.warning("This action cannot be undone.")
        acc_no = st.text_input("Account Number")
        pin = st.text_input("PIN", type="password")
        
        if st.button("Confirm Delete"):
            success, msg = bank.delete_account(acc_no, pin)
            if success:
                st.success(msg)
            else:
                st.error(msg)

if __name__ == "__main__":
    main()