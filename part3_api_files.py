import requests
import json
from datetime import datetime

# --- Task 4: Logging Utility ---
# We define this first so we can use it throughout the script
def log_error(function_name, error_message):
    """
    Appends a timestamped error message to error_log.txt.
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] ERROR in {function_name}: {error_message}\n"
    
    with open("error_log.txt", "a", encoding="utf-8") as log_file:
        log_file.write(log_entry)

# --- Task 1: File Read & Write Basics ---
def task_1_file_operations():
    print("\n--- Task 1: File Operations ---")
    filename = "python_notes.txt"
    
    # Part A: Write and Append
    notes = [
        "Topic 1: Variables store data. Python is dynamically typed.",
        "Topic 2: Lists are ordered and mutable.",
        "Topic 3: Dictionaries store key-value pairs.",
        "Topic 4: Loops automate repetitive tasks.",
        "Topic 5: Exception handling prevents crashes."
    ]
    
    try:
        # Write mode
        with open(filename, "w", encoding="utf-8") as f:
            for line in notes:
                f.write(line + "\n")
        print("File written successfully.")
        
        # Append mode
        with open(filename, "a", encoding="utf-8") as f:
            f.write("Topic 6: Modules keep code organized.\n")
            f.write("Topic 7: APIs allow systems to communicate.\n")
        print("Lines appended.")
        
    except Exception as e:
        log_error("task_1_write", str(e))

    # Part B: Read and Search
    print("\nReading File Contents:")
    try:
        with open(filename, "r", encoding="utf-8") as f:
            lines = f.readlines()
            
        for index, line in enumerate(lines, 1):
            print(f"{index}. {line.strip()}")
            
        print(f"\nTotal number of lines: {len(lines)}")
        
        keyword = input("\nEnter a keyword to search in the notes: ").lower()
        found = False
        for line in lines:
            if keyword in line.lower():
                print(f"Match found: {line.strip()}")
                found = True
        if not found:
            print(f"No lines found containing '{keyword}'.")
            
    except FileNotFoundError:
        print("Error: The file was not found.")

# --- Task 3 & 4 Helper: API Wrapper ---
def safe_api_request(method, url, **kwargs):
    """
    Wraps requests in try-except to handle connection and timeout errors.
    """
    try:
        response = requests.request(method, url, timeout=5, **kwargs)
        return response
    except requests.exceptions.ConnectionError:
        msg = "Connection failed. Please check your internet."
        print(msg)
        log_error("safe_api_request", f"ConnectionError — {msg}")
    except requests.exceptions.Timeout:
        msg = "Request timed out. Try again later."
        print(msg)
        log_error("safe_api_request", f"Timeout — {msg}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        log_error("safe_api_request", str(e))
    return None

# --- Task 2: API Integration ---
def task_2_api_integration():
    print("\n--- Task 2: API Integration ---")
    
    # Step 1: Fetch 20 products
    url = "https://dummyjson.com/products?limit=20"
    response = safe_api_request("GET", url)
    
    if response and response.status_code == 200:
        data = response.json()
        products = data.get("products", [])
        
        print(f"{'ID':<4} | {'Title':<30} | {'Category':<15} | {'Price':<8} | {'Rating'}")
        print("-" * 75)
        for p in products:
            print(f"{p['id']:<4} | {p['title'][:30]:<30} | {p['category']:<15} | ${p['price']:<7} | {p['rating']}")

        # Step 2: Filter (Rating >= 4.5) and Sort (Price Descending)
        filtered = [p for p in products if p['rating'] >= 4.5]
        sorted_products = sorted(filtered, key=lambda x: x['price'], reverse=True)
        
        print("\nFiltered (Rating >= 4.5) & Sorted (Price Descending):")
        for p in sorted_products:
            print(f"${p['price']} - {p['title']} (Rating: {p['rating']})")
    
    # Step 3: Search Category
    print("\nLaptops Category:")
    cat_res = safe_api_request("GET", "https://dummyjson.com/products/category/laptops")
    if cat_res and cat_res.status_code == 200:
        for p in cat_res.json().get("products", []):
            print(f"Laptop: {p['title']} | Price: ${p['price']}")

    # Step 4: POST Request
    print("\nSimulating POST request...")
    new_product = {
        "title": "My Custom Product",
        "price": 999,
        "category": "electronics",
        "description": "A product I created via API"
    }
    post_res = safe_api_request("POST", "https://dummyjson.com/products/add", json=new_product)
    if post_res:
        print("Response from POST:", post_res.json())

# --- Task 3: Exception Handling ---
def safe_divide(a, b):
    try:
        return a / b
    except ZeroDivisionError:
        return "Error: Cannot divide by zero"
    except TypeError:
        return "Error: Invalid input types"

def read_file_safe(filename):
    try:
        with open(filename, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.")
        return None
    finally:
        print("File operation attempt complete.")

def task_3_and_4_robustness():
    print("\n--- Task 3: Exception Handling ---")
    
    # Part A: Calculator
    print(f"10/2: {safe_divide(10, 2)}")
    print(f"10/0: {safe_divide(10, 0)}")
    print(f"ten/2: {safe_divide('ten', 2)}")
    
    # Part B: Guarded File Reader
    print("\nReading existing file:")
    read_file_safe("python_notes.txt")
    print("\nReading non-existent file:")
    read_file_safe("ghost_file.txt")
    
    # Part D: Input Validation Loop
    print("\n--- Product Lookup Loop ---")
    while True:
        user_input = input("Enter a product ID (1–100) or 'quit': ").lower()
        if user_input == 'quit':
            break
        
        if not user_input.isdigit() or not (1 <= int(user_input) <= 100):
            print("Invalid input. Please enter a number between 1 and 100.")
            continue
            
        res = safe_api_request("GET", f"https://dummyjson.com/products/{user_input}")
        if res:
            if res.status_code == 200:
                p = res.json()
                print(f"Result: {p['title']} - ${p['price']}")
            elif res.status_code == 404:
                print("Product not found.")
                log_error("lookup_product", f"HTTPError — 404 Not Found for product ID {user_input}")

    # Task 4 triggers
    print("\n--- Triggering Logged Errors ---")
    # 1. Connection Error
    safe_api_request("GET", "https://this-host-does-not-exist-xyz.com/api")
    # 2. HTTP 404 Error (Already handled in loop, but forcing one here for the requirement)
    res_404 = safe_api_request("GET", "https://dummyjson.com/products/999")
    if res_404 and res_404.status_code != 200:
        log_error("lookup_product", f"HTTPError — {res_404.status_code} Not Found for product ID 999")
        print("Logged 404 error for ID 999.")

    # Final: Print Error Log
    print("\n--- Final Error Log Contents ---")
    log_content = read_file_safe("error_log.txt")
    if log_content:
        print(log_content)

if __name__ == "__main__":
    task_1_file_operations()
    task_2_api_integration()
    task_3_and_4_robustness()