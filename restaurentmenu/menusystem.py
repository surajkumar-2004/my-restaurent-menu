#!/usr/bin/env python3
"""
Simple Restaurant Menu Manager
- stores the menu in menu.json
- CLI driven
- optional PDF export
"""
from __future__ import annotations
import json, os, textwrap, shutil, sys
from dataclasses import dataclass, asdict
from typing import List

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    HAS_REPORTLAB = True
except ImportError:
    HAS_REPORTLAB = False

MENU_FILE = "menu.json"

# ----------------------------------------------------------------------
@dataclass
class Dish:
    name: str
    category: str
    price: float
    description: str = ""

# ----------------------------------------------------------------------
class Menu:
    def __init__(self, dishes: List[Dish] | None = None):
        self.dishes: List[Dish] = dishes or []

    # ----------------------------------------------
    # CRUD helpers
    # ----------------------------------------------
    def add_dish(self, dish: Dish):
        if any(d.name.lower() == dish.name.lower() for d in self.dishes):
            print(f"Dish '{dish.name}' already exists.")
            return
        self.dishes.append(dish)
        print("✓ Added.")

    def remove_dish(self, name: str):
        for idx, d in enumerate(self.dishes):
            if d.name.lower() == name.lower():
                del self.dishes[idx]
                print("✓ Removed.")
                return
        print("Dish not found.")

    def update_price(self, name: str, new_price: float):
        for d in self.dishes:
            if d.name.lower() == name.lower():
                d.price = new_price
                print("✓ Price updated.")
                return
        print("Dish not found.")

    # ----------------------------------------------
    # I/O
    # ----------------------------------------------
    def save(self, path=MENU_FILE):
        with open(path, "w", encoding="utf-8") as f:
            json.dump([asdict(d) for d in self.dishes], f, indent=2, ensure_ascii=False)

    @classmethod
    def load(cls, path=MENU_FILE) -> "Menu":
        if not os.path.exists(path):
            return cls()
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return cls([Dish(**d) for d in data])

    # ----------------------------------------------
    # Display
    # ----------------------------------------------
    def print_console(self):
        if not self.dishes:
            print("Menu is empty.")
            return
        grouped = {}
        for d in self.dishes:
            grouped.setdefault(d.category, []).append(d)
        width = shutil.get_terminal_size((60, 20)).columns
        print("\n" + "═" * width)
        print("RESTAURANT MENU".center(width))
        print("═" * width)
        for cat, items in grouped.items():
            print(f"\n{cat.upper()}\n" + "-" * len(cat))
            for dish in items:
                left = f"{dish.name} - ${dish.price:.2f}"
                right = textwrap.fill(dish.description, width - len(left) - 5)
                print(f"{left:<30} {right}")
        print("═" * width + "\n")

    def to_pdf(self, filename="menu.pdf"):
        if not HAS_REPORTLAB:
            print("Install 'reportlab' for PDF export.")
            return
        c = canvas.Canvas(filename, pagesize=letter)
        width, height = letter
        y = height - 50
        c.setFont("Helvetica-Bold", 20)
        c.drawCentredText(width / 2, y, "RESTAURANT MENU")
        y -= 40
        grouped = {}
        for d in self.dishes:
            grouped.setdefault(d.category, []).append(d)
        c.setFont("Helvetica", 11)
        for cat, items in grouped.items():
            c.setFont("Helvetica-Bold", 14)
            c.drawString(50, y, cat.upper())
            y -= 20
            c.setFont("Helvetica", 11)
            for dish in items:
                line = f"{dish.name} - ${dish.price:.2f}"
                c.drawString(60, y, line)
                y -= 14
                if dish.description:
                    for ln in textwrap.wrap(dish.description, 75):
                        c.drawString(70, y, ln)
                        y -= 12
                y -= 6
                if y < 80:
                    c.showPage()
                    y = height - 50
        c.save()
        print(f"✓ PDF saved as {filename}")

# ----------------------------------------------------------------------
def take_order(menu: Menu):
    if not menu.dishes:
        print("No dishes available.")
        return
    order = {}
    while True:
        name = input("Dish to add (blank to finish): ").strip()
        if not name:
            break
        dish = next((d for d in menu.dishes if d.name.lower() == name.lower()), None)
        if not dish:
            print("Dish not found.")
            continue
        qty = int(input("Quantity: ") or "1")
        order[dish] = order.get(dish, 0) + qty
    if not order:
        print("Empty order.")
        return
    print("\n--- ORDER ---")
    total = 0
    for dish, qty in order.items():
        sub = dish.price * qty
        total += sub
        print(f"{dish.name} x{qty} = ${sub:.2f}")
    print(f"TOTAL: ${total:.2f}\n")

# ----------------------------------------------------------------------
def main():
    menu = Menu.load()
    actions = {
        "1": ("Add dish", lambda: menu.add_dish(
            Dish(
                input("Name: ").strip(),
                input("Category (e.g., Appetizer): ").strip(),
                float(input("Price: ")),
                input("Description (optional): ").strip()
            )
        )),
        "2": ("Remove dish", lambda: menu.remove_dish(input("Name: ").strip())),
        "3": ("Update price", lambda: menu.update_price(
            input("Name: ").strip(),
            float(input("New price: "))
        )),
        "4": ("Print menu (console)", menu.print_console),
        "5": ("Export PDF", menu.to_pdf),
        "6": ("Take order", lambda: take_order(menu)),
        "0": ("Save & Exit", lambda: (menu.save(), print("Goodbye!"), sys.exit(0))),
    }
    while True:
        print("\n=== RESTAURANT MENU SYSTEM ===")
        for k, (desc, _) in actions.items():
            print(f"{k}. {desc}")
        choice = input("Select> ").strip()
        action = actions.get(choice)
        if action:
            try:
                action[1]()
            except (KeyboardInterrupt, EOFError):
                break
            except Exception as e:
                print("Error:", e)
        else:
            print("Invalid choice.")
    menu.save()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nAborted.")