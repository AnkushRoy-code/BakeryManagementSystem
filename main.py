import sqlite3
import os
import sys
import datetime
from rich.console import Console
from rich.table import Table

db_was_missing = not os.path.exists("./bakery.db")

con = sqlite3.connect("bakery.db")
cur = con.cursor()
c=Console()

# Functions
def create_table():
    """
    Creates required table items
    """

    cur.execute("""
        create table if not exists items (
            item_id integer primary key autoincrement,
            name text,
            category text,
            price real,
            expiry_date text,
            stock integer
        )
    """)
    con.commit()

def add_data():
    """AI: Insert sample records for testing."""

    # sample bakery items (name, category, price, expiry_date, stock)
    sample_items = [
        ("Chocolate Croissant", "Pastry", 45.00, "2025-11-20", 12),
        ("Sourdough Loaf", "Bread", 120.00, "2025-11-22", 8),
        ("Banana Muffin", "Muffin", 35.00, "2025-11-19", 20),
        ("Almond Biscotti", "Cookie", 25.00, "2025-12-05", 30),
        ("Blueberry Tart", "Tart", 80.00, "2025-11-21", 6),
        ("Cinnamon Roll", "Pastry", 40.00, "2025-11-18", 14),
        ("Multigrain Bagel", "Bread", 30.00, "2025-11-20", 24),
        ("Lemon Drizzle Cake Slice", "Cake", 95.00, "2025-11-25", 10),
        ("Garlic Focaccia", "Bread", 55.00, "2025-11-22", 9),
        ("Chocolate Chip Cookie", "Cookie", 15.00, "2025-12-01", 50),
    ]

    for item in sample_items:
        add_item(list(item))

    con.commit()

def print_table(data: list, cols=[]):
    new_data = []
    for row in data:
        new_data.append(list(map(str, row)))

    table = Table(title="items", style="cyan")

    if (len(cols) == 0):
        for col in cur.description:
            table.add_column(col[0])
    else:
        for col in cols:
            table.add_column(col)

    for point in new_data:
        table.add_row(*point)
    c.print(table)

def add_item(data: list):
    """
    This function adds a new item to the "items" table.
    It takes all the data for a new row as a list
    """

    # Insert without item_id so SQLite will autoincrement it
    cur.execute("""
        insert into items (name, category, price, expiry_date, stock)
        values (?, ?, ?, ?, ?)
    """, tuple(data))

    con.commit()

def delete_item(item_id):
    """
    Deletes a particular item
    """
    cur.execute("""
        delete from items
        where item_id = ?
    """, (item_id,))

    con.commit()

# USAGE

def title(s):
    c.print(f"[bold underline cyan] {s} [/bold underline cyan]")

def pause(msg="[gray]\nPress Enter to continue...[/gray]"):
    c.input(msg)

# helper to take inputs
def custom_input(prompt, cast=str, default=None, allow_empty=False):
    v = input(prompt).strip()
    if v == "" and default is not None:
        return default
    if v == "" and allow_empty:
        return ""

    # type checking
    if cast == str:
        return v
    elif cast == int:
        if v.isdigit():
            return int(v)
        c.print("[red]Invalid input! enter a integer!![/red]")
    elif cast == float:
        # ai generated ***
        if v.replace('.', '', 1).lstrip('-').isdigit():
            return float(v)
        c.print("[red]Invalid input: expected float.[/red]")
        # ***
    else:
        c.print("[red]Invalid input[/red]")

# show details of a particular item using its id
def show_item_details(item_id):
    cur.execute("select * from items where item_id = ?", (item_id,))
    item = cur.fetchone()
    if not item:
        c.print("[red]Item not found.[/red]")
        return

    table=Table(title="item record",style="yellow")

    for col in cur.description:
        table.add_column(col[0])

    to_str = list(map(str, item))
    table.add_row(*to_str)
    c.print(table)

# take data, use add_item func to add item to the db
def _add_item():
    # TODO: add guardrails for inputting
    title("Add new item")
    n = input("Name: ").strip()
    cat = input("Category (e.g. Bread, Pastry): ").strip()
    p = custom_input("Price (INR): ", cast=float)
    e = input("Expiry date (YYYY-MM-DD): ").strip()
    s = custom_input("Stock (integer): ", cast=int)

    data = [n, cat, p, e, s]
    add_item(data)

def search_by_name():
    q = input("Search name: ").strip()
    output = cur.execute("select * from items where name like ?", (f"%{q}%",))
    if not output:
        c.print("[red]No item with the provided name found![/red]")
    print_table(output)

def search_by_category():
    q = input("Category: ").strip()
    output = cur.execute("SELECT * FROM items WHERE category LIKE ?", (f"%{q}%",))
    if not output:
        c.print("[red]No items with the provided category found![/red]")
    print_table(output)

def _delete_item():
    ID = custom_input("Item id to remove: ", cast=int)
    cur.execute("SELECT name FROM items WHERE item_id = ?", (ID,))
    row = cur.fetchone()
    if not row:
        c.print("[red]No such item.[/red]")
        return
    confirm = input(f"Delete '{row[0]}' (id {ID})? [y/n]: ").strip().lower()
    if confirm == 'y':
        delete_item(ID)
        c.print("[green]Deleted.[/green]")
    else:
        c.print("[yellow]Aborted.[/yellow]")

# lists all the items from the db
def view_all_items():
    output = cur.execute("select * from items")
    if not output:
        c.print("[red]No items present!![/red]")
    print_table(output)

def main_menu():
    while True:
        c.clear()
        title("ABC Bakery Management")
        print("""
        1) List all items
        2) View item details
        3) Add an item
        4) Remove an item
        5) Search by name
        6) Search by category
        0) Quit
        """)

        choice = input("Choose an option: ").strip()
        match choice:
            case '1':
                view_all_items()
                pause()
            case '2':
                item_id = custom_input("Item ID: ", cast=int)
                show_item_details(item_id)
                pause()
            case '3':
                _add_item()
                pause()
            case '4':
                _delete_item()
                pause()
            case '5':
                search_by_name()
                pause()
            case '6':
                search_by_category()
                pause()
            case '0':
                c.print("[yellow]Bye![/yellow]")
                break
            case _:
                c.print("[red]Invalid choice.[/red]")
                pause()

create_table()
if db_was_missing:
    add_data()
main_menu()
