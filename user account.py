import os #check if the file exists
import hashlib #encrypt password with SHA256
import sqlite3
from menu import show_main_menu  # Imports the EduTrack main menu function


def hash_password(password):
    encoded_text = password.encode("utf-8")
    sha_object = hashlib.sha256(encoded_text)
    result = sha_object.hexdigest()
    return result


def init_db():
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        username TEXT PRIMARY KEY,
        password_hash TEXT
    )
    ''')
    conn.commit()
    conn.close()


def save_users(user_data):
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    for username, pwdh in user_data.items():
        cursor.execute("""
            REPLACE INTO users (username, password_hash)
            VALUES (?, ?)
        """, (username, pwdh))
    conn.commit()
    conn.close()

def load_users():
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("SELECT username, password_hash FROM users")
    rows = cursor.fetchall()
    conn.close()

    users = {}
    for uname, phash in rows:
        users[uname] = phash
    return users

def logout(current_user):
    print(f"Goodbye {current_user}! You have logged out.")
    return None




def sign_up():
    users=load_users()
    username=input("Enter your username:")
    if username in users:
        print("username already exists!")
        return
    password=input("Enter password:")
    users[username]=hash_password(password)# Encrypt password and add new user into users dictionary
    save_users(users)# Save updated users dictionary back to text file
    print("Sign up  successful!")

def login():
    """Checks the username and password, then opens the main menu."""

    users=load_users()# Load all saved user data
    username=input("Username: ")
    password=input("password: ")
    if username in users and users[username]==hash_password(password):
        print("Login successsful!")
        show_main_menu(username)  # Opens the menu for the logged-in user
        return username
    print("Invalid username or password")
    return None# Return None, means login failed

def change_password(logged_username):
    if not logged_username:
        print("Please log in first")
        return
    users=load_users()# Reload latest user data
    old_pass=input("Enter old password:")
    if users[logged_username]!=hash_password(old_pass):
       print("Old password is incorrect")
       return
    new_pass=input("Enter new password:")
    users[logged_username]=hash_password(new_pass)
    save_users(users)
    print("Password updated successfully")

if __name__=="__main__":
    init_db()
    current_user=None
    while True:
        print("\n====User Account====")
        print("1.Sign up")
        print("2.Log in")
        print("3.Change password")
        print("4.Logout")
        print("5.Exit")
        choice=input("Choose: ")
        if choice=="1":
            sign_up()
        elif choice=="2":
            current_user=login()
        elif choice=="3":
            change_password(current_user)
        elif choice=="4":
            if current_user is None:
                print("You are not logged in yet!Cannot logout.")
            else:
                current_user=logout(current_user)
        elif choice=="5":
            print("Bye!")
            break
        else:
            print("Invalid option")