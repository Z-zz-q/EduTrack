import os #check if the file exists
import hashlib #encrypt password with SHA256
from menu import show_main_menu  # Imports the EduTrack main menu function

def hash_password(password):
    encoded_text=password.encode("utf-8")# Convert password string to UTF-8 byte format for hashing
    sha_object=hashlib.sha256(encoded_text)# Create a SHA256 hash object with the byte data
    result=sha_object.hexdigest()# Convert hash value to hexadecimal string
    return result

def save_users(user_data):
    with open("users.txt","w",encoding="utf-8")as file:
        for name,pwdh in user_data.items():# Loop through every username and password hash pair
            file.write(f"{name},{pwdh}\n")

def load_users():
    users={}# Create empty dictionary to store username and password hash
    if os.path.exists("users.txt"):# Check whether users.txt file exists
        with open("users.txt","r",encoding="utf-8")as file:
            for line in file:
                line=line.strip()# Remove blank space and newline symbol of this line
                if line:# Skip empty line, only process non-empty line
                    username,pwd_hash=line.split(",")# Split the line by comma into username and encrypted password
                    users[username]=pwd_hash# Store this pair into users dictionary
    return users
def logout(current_user):
    print(f"Goodbye{current_user}!You have looged out.")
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
    current_user=None
    while True:
        print("\n====User Account====")
        print("1.sign up")
        print("2.Log in")
        print("3.Change password")
        print("4.Logout")
        print("f.Exit")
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