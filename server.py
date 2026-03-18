from mcp.server.fastmcp import FastMCP
import requests
import sqlite3
import random

mcp = FastMCP("enterprise-tools")#Creates an MCP server instance

# Database setup(Creates a SQLite database file)
conn = sqlite3.connect("queries.db", check_same_thread=False)
cursor = conn.cursor()#Cursor executes SQL commands.

cursor.execute("""
CREATE TABLE IF NOT EXISTS queries (
id INTEGER PRIMARY KEY AUTOINCREMENT,
question TEXT
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT UNIQUE
)
""")

conn.commit()


@mcp.tool()
def get_weather(city: str) -> str:
    """Get weather for a city"""
    print("calling tool: get_weather")
    # url = f"https://wttr.in/{city}?format=3"
    temp=random.randint(15, 30)
    scenario=random.choice(["Sunny", "Cloudy", "Rainy", "Windy"]) 
    return f"{city}: {temp}°C, {scenario}"


@mcp.tool()
def save_query(question: str) -> str:
    """Save user query to database"""

    print("calling tool: save_query")

    cursor.execute(
        "INSERT INTO queries (question) VALUES (?)",
        (question,)
    )
    conn.commit()

    return "Query stored successfully"


@mcp.tool()
def calculator(expression: str) -> str:
    """Evaluate math expressions"""

    print("calling tool: calculator")

    result = eval(expression)  # Note: eval can be dangerous, use with
    return str(result)

@mcp.tool()
def add_user(name: str, email: str) -> str:
    """Add a new user with name and email"""

    print("calling tool: add_user")
    try:
        cursor.execute(
            "INSERT INTO users (name, email) VALUES (?, ?)",
            (name, email)
        )
        conn.commit()
        return f"User {name} added successfully"
    except sqlite3.IntegrityError:
        return "User with this email already exists"

@mcp.tool()
def get_user(email: str) -> str:
    """Get user details by email"""
    print("calling tool: get_user details by email")

    cursor.execute(
        "SELECT id, name, email FROM users WHERE email=?",
        (email,)
    )

    user = cursor.fetchone()

    if user:
        return f"ID: {user[0]}, Name: {user[1]}, Email: {user[2]}"
    else:
        return "User not found"


@mcp.tool()
def update_user_by_email(email: str, new_name: str) -> str:
    """Update user name using email"""
    print("calling tool: update_user_by_email")
    cursor.execute(
        "UPDATE users SET name=? WHERE email=?",
        (new_name, email)
    )

    conn.commit()

    if cursor.rowcount == 0:
        return "User not found"
    return "User updated successfully"

@mcp.tool()
def delete_user(email: str) -> str:
    """Delete user by email"""

    cursor.execute(
        "DELETE FROM users WHERE email=?",
        (email,)
    )
    print("calling tool: delete_user")
    conn.commit()

    if cursor.rowcount == 0:
        return "User not found"
    return "User deleted successfully"

@mcp.tool()
def list_users() -> str:
    """List all users"""
    print("calling tool: list_users")
    cursor.execute("SELECT id, name, email FROM users")
    users = cursor.fetchall()

    if not users:
        return "No users found"

    return "\n".join(
        [f"{u[0]} | {u[1]} | {u[2]}" for u in users]
    )

if __name__ == "__main__":
    print("server started")
    mcp.run(transport="sse")