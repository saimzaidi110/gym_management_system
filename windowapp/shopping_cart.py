
from tkinter import *
from tkinter import messagebox
from datetime import datetime
import random

# Items dictionary
items = {
    "Soap": 50,
    "Butter": 70,
    "Mouse": 100
}

def generate_bill():
    try:
        bill_items = []
        total = 0
        
        for item, qty_var in quantities.items():
            qty = qty_var.get()
            if qty > 0:
                subtotal = items[item] * qty
                bill_items.append((item, qty, subtotal))
                total += subtotal
        
        if total == 0:
            messagebox.showwarning("Empty Cart", "Please add items to cart!")
            return
        
        # Calculate discount
        if total >= 10000:
            discount = total * 0.10
            discount_percent = 10
        elif total >= 1000:
            discount = total * 0.05
            discount_percent = 5
        else:
            discount = 0
            discount_percent = 0
        
        after_discount = total - discount
        gst = after_discount * 0.18
        final = after_discount + gst
        
        # Get customer name
        customer = customer_entry.get().strip()
        if not customer:
            customer = "Guest"
        
        # Generate bill number
        bill_number = random.randint(1000, 9999)
        
        # Display receipt
        receipt_text.config(state=NORMAL)
        receipt_text.delete(1.0, END)
        receipt_text.insert(END, "\n")
        receipt_text.insert(END, "    ╔═══════════════════════════════╗\n", "header")
        receipt_text.insert(END, "    ║   SUPER SHOP RECEIPT      ║\n", "header")
        receipt_text.insert(END, "    ╚═══════════════════════════════╝\n", "header")
        receipt_text.insert(END, f"\n    Bill #: {bill_number}\n", "bill_num")
        receipt_text.insert(END, f"    Customer: {customer}\n", "customer")
        receipt_text.insert(END, f"    📅 {datetime.now().strftime('%d-%m-%Y')}  ⏰ {datetime.now().strftime('%I:%M %p')}\n\n", "date")
        
        for item, qty, subtotal in bill_items:
            receipt_text.insert(END, f"    {item:12} ", "item")
            receipt_text.insert(END, f"x {qty:<2}  ", "qty")
            receipt_text.insert(END, f"Rs {subtotal}\n", "price")
        
        receipt_text.insert(END, "\n    " + "─" * 30 + "\n", "line")
        receipt_text.insert(END, f"    Subtotal:         Rs {total}\n", "subtotal")
        if discount > 0:
            receipt_text.insert(END, f"    🎁 Discount ({discount_percent}%):   Rs {discount}\n", "discount")
            receipt_text.insert(END, f"    After Discount:   Rs {after_discount}\n", "subtotal")
        receipt_text.insert(END, f"    GST (18%):        Rs {gst:.2f}\n", "gst")
        receipt_text.insert(END, "    " + "═" * 30 + "\n", "line")
        receipt_text.insert(END, f"\n    💰 TOTAL:      Rs {final:.2f}\n\n", "total")
        receipt_text.insert(END, "    Thank you for shopping with us!\n", "footer")
        receipt_text.config(state=DISABLED)
        
    except Exception as e:
        messagebox.showerror("Error", "Invalid input!")

def save_receipt():
    content = receipt_text.get(1.0, END).strip()
    if not content:
        messagebox.showwarning("Empty", "Generate a bill first!")
        return
    
    try:
        with open("receipt.txt", "w", encoding="utf-8") as file:
            file.write(content)
        messagebox.showinfo("✅ Saved", "Receipt saved successfully!")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to save: {str(e)}")

def clear_all():
    for qty_var in quantities.values():
        qty_var.set(0)
    receipt_text.config(state=NORMAL)
    receipt_text.delete(1.0, END)
    receipt_text.config(state=DISABLED)
    customer_entry.delete(0, END)

def add_item():
    name = item_name_entry.get().strip()
    price = item_price_entry.get().strip()
    
    if not name or not price:
        messagebox.showwarning("⚠️ Input Error", "Please enter both name and price!")
        return
    
    try:
        items[name] = int(price)
        quantities[name] = IntVar(value=0)
        refresh_items()
        item_name_entry.delete(0, END)
        item_price_entry.delete(0, END)
        messagebox.showinfo("✅ Success", f"'{name}' added successfully!")
    except:
        messagebox.showerror("❌ Error", "Price must be a number!")

def remove_item():
    name = remove_item_entry.get().strip()
    if name in items:
        del items[name]
        del quantities[name]
        refresh_items()
        remove_item_entry.delete(0, END)
        messagebox.showinfo("✅ Success", f"'{name}' removed successfully!")
    else:
        messagebox.showerror("❌ Error", "Item not found!")

def update_price():
    name = update_item_entry.get().strip()
    new_price = update_price_entry.get().strip()
    
    if not name or not new_price:
        messagebox.showwarning("⚠️ Input Error", "Please enter both item name and new price!")
        return
    
    if name in items:
        try:
            old_price = items[name]
            items[name] = int(new_price)
            refresh_items()
            update_item_entry.delete(0, END)
            update_price_entry.delete(0, END)
            messagebox.showinfo("✅ Success", f"'{name}' price updated!\nOld: Rs {old_price} → New: Rs {new_price}")
        except:
            messagebox.showerror("❌ Error", "Price must be a number!")
    else:
        messagebox.showerror("❌ Error", f"Item '{name}' not found!")

def on_enter(e, btn, color):
    btn['background'] = color

def on_leave(e, btn, color):
    btn['background'] = color

def refresh_items():
    for widget in items_container.winfo_children():
        widget.destroy()
    
    colors = ["#ffffff", "#f8f9fa"]
    for idx, (item, price) in enumerate(items.items()):
        item_frame = Frame(items_container, bg=colors[idx % 2], pady=8, relief=FLAT)
        item_frame.pack(fill=X, padx=5, pady=2)
        
        Label(item_frame, text="🛍️", font=("Arial", 12), bg=colors[idx % 2]).pack(side=LEFT, padx=(10, 5))
        Label(item_frame, text=item, font=("Arial", 11, "bold"), bg=colors[idx % 2], anchor=W, width=12).pack(side=LEFT, padx=5)
        Label(item_frame, text=f"Rs {price}", font=("Arial", 11), bg=colors[idx % 2], fg="#2c3e50", width=8).pack(side=LEFT, padx=5)
        
        qty_frame = Frame(item_frame, bg=colors[idx % 2])
        qty_frame.pack(side=RIGHT, padx=10)
        
        Label(qty_frame, text="Qty:", font=("Arial", 9), bg=colors[idx % 2], fg="#7f8c8d").pack(side=LEFT, padx=(0, 5))
        qty_entry = Entry(qty_frame, textvariable=quantities[item], font=("Arial", 11, "bold"), width=6, 
                         justify=CENTER, relief=SOLID, bd=1, highlightthickness=2, 
                         highlightbackground="#3498db", highlightcolor="#2980b9")
        qty_entry.pack(side=LEFT)

# Main window
root = Tk()
root.title("Super Shop Billing System")
root.geometry("1100x750")
root.config(bg="#ecf0f1")

# Header
header = Frame(root, bg="#1abc9c", height=80)
header.pack(fill=X)
header.pack_propagate(False)

header_inner = Frame(header, bg="#1abc9c")
header_inner.place(relx=0.5, rely=0.5, anchor=CENTER)

Label(header_inner, text="🛒", font=("Arial", 32), bg="#1abc9c", fg="white").pack(side=LEFT, padx=10)
Label(header_inner, text="SUPER SHOP", font=("Arial", 28, "bold"), bg="#1abc9c", fg="white").pack(side=LEFT)
Label(header_inner, text="Billing System", font=("Arial", 12), bg="#1abc9c", fg="#ecf0f1").pack(side=LEFT, padx=(10, 0))

# Main container
main = Frame(root, bg="#ecf0f1")
main.pack(fill=BOTH, expand=True, padx=25, pady=20)

# LEFT SIDE
left = Frame(main, bg="white", relief=SOLID, bd=1)
left.grid(row=0, column=0, sticky="nsew", padx=(0, 15))

products_header = Frame(left, bg="#3498db", height=50)
products_header.pack(fill=X)
products_header.pack_propagate(False)
Label(products_header, text="📦 Available Products", font=("Arial", 15, "bold"), 
      bg="#3498db", fg="white").pack(pady=12)

items_scroll_frame = Frame(left, bg="white")
items_scroll_frame.pack(fill=BOTH, expand=True, pady=10)

items_container = Frame(items_scroll_frame, bg="white")
items_container.pack(fill=BOTH, expand=True)

quantities = {}
for item in items.keys():
    quantities[item] = IntVar(value=0)
refresh_items()

# Manage Inventory Section
manage_frame = Frame(left, bg="white", relief=SOLID, bd=1)
manage_frame.pack(fill=X, padx=10, pady=10)

manage_header = Frame(manage_frame, bg="#34495e", height=40)
manage_header.pack(fill=X)
manage_header.pack_propagate(False)
Label(manage_header, text="⚙️ Manage Inventory", font=("Arial", 12, "bold"), 
      bg="#34495e", fg="white").pack(pady=8)

manage_content = Frame(manage_frame, bg="white", padx=15, pady=15)
manage_content.pack(fill=X)

manage_content.columnconfigure(1, weight=1)
manage_content.columnconfigure(2, weight=1)
manage_content.columnconfigure(3, weight=0)

# Add Item
Label(manage_content, text="➕ Add", font=("Arial", 10, "bold"), bg="white", 
      fg="#27ae60", width=8, anchor=W).grid(row=0, column=0, sticky=W, pady=8)

item_name_entry = Entry(manage_content, font=("Arial", 10), width=18, relief=SOLID, 
                        bd=1, highlightthickness=1, highlightbackground="#bdc3c7")
item_name_entry.grid(row=0, column=1, padx=5, sticky=EW)

item_price_entry = Entry(manage_content, font=("Arial", 10), width=10, relief=SOLID, 
                         bd=1, highlightthickness=1, highlightbackground="#bdc3c7")
item_price_entry.grid(row=0, column=2, padx=5, sticky=EW)

add_btn = Button(manage_content, text="Add Item", command=add_item, bg="#27ae60", fg="white", 
                 font=("Arial", 9, "bold"), relief=FLAT, cursor="hand2", width=12, bd=0, pady=6)
add_btn.grid(row=0, column=3, padx=(5, 0), sticky=E)
add_btn.bind("<Enter>", lambda e: on_enter(e, add_btn, "#229954"))
add_btn.bind("<Leave>", lambda e: on_leave(e, add_btn, "#27ae60"))

# Update Price
Label(manage_content, text="🔄 Update", font=("Arial", 10, "bold"), bg="white", 
      fg="#e67e22", width=8, anchor=W).grid(row=1, column=0, sticky=W, pady=8)

update_item_entry = Entry(manage_content, font=("Arial", 10), width=18, relief=SOLID, 
                          bd=1, highlightthickness=1, highlightbackground="#bdc3c7")
update_item_entry.grid(row=1, column=1, padx=5, sticky=EW)

update_price_entry = Entry(manage_content, font=("Arial", 10), width=10, relief=SOLID, 
                           bd=1, highlightthickness=1, highlightbackground="#bdc3c7")
update_price_entry.grid(row=1, column=2, padx=5, sticky=EW)

upd_btn = Button(manage_content, text="Update Price", command=update_price, bg="#e67e22", fg="white", 
                 font=("Arial", 9, "bold"), relief=FLAT, cursor="hand2", width=12, bd=0, pady=6)
upd_btn.grid(row=1, column=3, padx=(5, 0), sticky=E)
upd_btn.bind("<Enter>", lambda e: on_enter(e, upd_btn, "#ca6f1e"))
upd_btn.bind("<Leave>", lambda e: on_leave(e, upd_btn, "#e67e22"))

# Remove Item
Label(manage_content, text="❌ Remove", font=("Arial", 10, "bold"), bg="white", 
      fg="#e74c3c", width=8, anchor=W).grid(row=2, column=0, sticky=W, pady=8)

remove_item_entry = Entry(manage_content, font=("Arial", 10), width=18, relief=SOLID, 
                          bd=1, highlightthickness=1, highlightbackground="#bdc3c7")
remove_item_entry.grid(row=2, column=1, padx=5, sticky=EW, columnspan=2)

rem_btn = Button(manage_content, text="Remove Item", command=remove_item, bg="#e74c3c", fg="white", 
                 font=("Arial", 9, "bold"), relief=FLAT, cursor="hand2", width=12, bd=0, pady=6)
rem_btn.grid(row=2, column=3, padx=(5, 0), sticky=E)
rem_btn.bind("<Enter>", lambda e: on_enter(e, rem_btn, "#c0392b"))
rem_btn.bind("<Leave>", lambda e: on_leave(e, rem_btn, "#e74c3c"))

# RIGHT SIDE - Receipt
right = Frame(main, bg="white", relief=SOLID, bd=1)
right.grid(row=0, column=1, sticky="nsew")

receipt_header = Frame(right, bg="#9b59b6", height=50)
receipt_header.pack(fill=X)
receipt_header.pack_propagate(False)
Label(receipt_header, text="🧾 Receipt Preview", font=("Arial", 15, "bold"), 
      bg="#9b59b6", fg="white").pack(pady=12)

# Customer Name Section - NEW!
customer_frame = Frame(right, bg="white", pady=10)
customer_frame.pack(fill=X, padx=15)

Label(customer_frame, text="👤 Customer Name:", font=("Arial", 10, "bold"), 
      bg="white", fg="#2c3e50").pack(side=LEFT, padx=(0, 10))
customer_entry = Entry(customer_frame, font=("Arial", 11), width=25, relief=SOLID, 
                       bd=1, highlightthickness=1, highlightbackground="#bdc3c7")
customer_entry.pack(side=LEFT)

# Receipt Text
receipt_frame = Frame(right, bg="#f8f9fa", relief=FLAT)
receipt_frame.pack(padx=15, pady=10, fill=BOTH, expand=True)

receipt_text = Text(receipt_frame, font=("Courier New", 10), wrap=WORD,
                    relief=FLAT, bd=0, bg="#ffffff", fg="#2c3e50",
                    padx=15, pady=15)

receipt_text.pack(fill=BOTH, expand=True)
receipt_text.config(state=DISABLED)

# Text tags for styling
receipt_text.tag_config("header", foreground="#8e44ad", font=("Courier New", 10, "bold"))
receipt_text.tag_config("bill_num", foreground="#e74c3c", font=("Courier New", 10, "bold"))
receipt_text.tag_config("customer", foreground="#3498db", font=("Courier New", 10, "bold"))
receipt_text.tag_config("date", foreground="#7f8c8d", font=("Courier New", 9))
receipt_text.tag_config("item", foreground="#2c3e50", font=("Courier New", 10, "bold"))
receipt_text.tag_config("qty", foreground="#95a5a6", font=("Courier New", 10))
receipt_text.tag_config("price", foreground="#27ae60", font=("Courier New", 10, "bold"))
receipt_text.tag_config("subtotal", foreground="#34495e", font=("Courier New", 10))
receipt_text.tag_config("discount", foreground="#e74c3c", font=("Courier New", 10, "bold"))
receipt_text.tag_config("gst", foreground="#3498db", font=("Courier New", 10))
receipt_text.tag_config("total", foreground="#27ae60", font=("Courier New", 12, "bold"))
receipt_text.tag_config("footer", foreground="#95a5a6", font=("Courier New", 9, "italic"))
receipt_text.tag_config("line", foreground="#bdc3c7")

# Buttons
button_frame = Frame(right, bg="white")
button_frame.pack(pady=15)

gen_btn = Button(button_frame, text="🧮 Generate Bill", command=generate_bill, bg="#3498db", fg="white", 
                 font=("Arial", 11, "bold"), relief=FLAT, cursor="hand2", width=16, pady=10, bd=0)
gen_btn.grid(row=0, column=0, padx=5)
gen_btn.bind("<Enter>", lambda e: on_enter(e, gen_btn, "#2980b9"))
gen_btn.bind("<Leave>", lambda e: on_leave(e, gen_btn, "#3498db"))

save_btn = Button(button_frame, text="💾 Save Receipt", command=save_receipt, bg="#27ae60", fg="white", 
                  font=("Arial", 11, "bold"), relief=FLAT, cursor="hand2", width=16, pady=10, bd=0)
save_btn.grid(row=0, column=1, padx=5)
save_btn.bind("<Enter>", lambda e: on_enter(e, save_btn, "#229954"))
save_btn.bind("<Leave>", lambda e: on_leave(e, save_btn, "#27ae60"))

clear_btn = Button(button_frame, text="🗑️ Clear All", command=clear_all, bg="#95a5a6", fg="white", 
                   font=("Arial", 11, "bold"), relief=FLAT, cursor="hand2", width=33, pady=10, bd=0)
clear_btn.grid(row=1, column=0, columnspan=2, pady=8)
clear_btn.bind("<Enter>", lambda e: on_enter(e, clear_btn, "#7f8c8d"))
clear_btn.bind("<Leave>", lambda e: on_leave(e, clear_btn, "#95a5a6"))

# Grid weights
main.columnconfigure(0, weight=1)
main.columnconfigure(1, weight=1)
main.rowconfigure(0, weight=1)

root.mainloop()