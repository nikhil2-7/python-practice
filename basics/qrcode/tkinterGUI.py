# upi_qr_gui.py
"""
Simple Tkinter GUI to generate UPI payment QR codes.
Dependencies:
    pip install qrcode[pil] pillow
Run:
    python upi_qr_gui.py
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import qrcode
from urllib.parse import quote
import os

def build_upi_uri(upi_id, payee_name=None, amount=None, note=None, currency="INR"):
    if not upi_id:
        raise ValueError("UPI ID is required")
    params = [f"pa={upi_id}"]
    if payee_name:
        params.append(f"pn={quote(payee_name)}")
    if amount:
        # ensure numeric format with two decimals if it's float-like
        try:
            # allow integer or float as string
            am = float(amount)
            params.append(f"am={format(am, '.2f')}")
        except ValueError:
            # if not a number, still append raw
            params.append(f"am={quote(amount)}")
    if note:
        params.append(f"tn={quote(note)}")
    if currency:
        params.append(f"cu={currency}")
    return "upi://pay?" + "&".join(params)

def generate_qr_file(uri, path, box_size=10, border=4):
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,
                       box_size=box_size, border=border)
    qr.add_data(uri)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    # ensure directory exists
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    if not path.lower().endswith(".png"):
        path += ".png"
    img.save(path)
    return path

def on_generate():
    upi_id = entry_upi.get().strip()
    pn = entry_name.get().strip()
    am = entry_amount.get().strip()
    tn = entry_note.get().strip()
    filename = entry_file.get().strip() or "upi_qr.png"

    if not upi_id:
        messagebox.showerror("Error", "Please enter a UPI ID (pa).")
        return

    try:
        uri = build_upi_uri(upi_id, payee_name=pn or None, amount=am or None, note=tn or None)
        saved = generate_qr_file(uri, filename)
        messagebox.showinfo("Success", f"Saved QR as:\n{saved}\n\nYou can scan with GooglePay/PhonePe/BHIM/etc.")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def browse_file():
    fn = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG image","*.png")])
    if fn:
        entry_file.delete(0, tk.END)
        entry_file.insert(0, fn)

root = tk.Tk()
root.title("UPI QR Generator")

frm = ttk.Frame(root, padding=12)
frm.grid(row=0, column=0, sticky="nsew")

ttk.Label(frm, text="UPI ID (pa) *").grid(row=0, column=0, sticky="w")
entry_upi = ttk.Entry(frm, width=40)
entry_upi.grid(row=0, column=1, padx=6, pady=4)

ttk.Label(frm, text="Payee Name (pn)").grid(row=1, column=0, sticky="w")
entry_name = ttk.Entry(frm, width=40)
entry_name.grid(row=1, column=1, padx=6, pady=4)

ttk.Label(frm, text="Amount (am)").grid(row=2, column=0, sticky="w")
entry_amount = ttk.Entry(frm, width=40)
entry_amount.grid(row=2, column=1, padx=6, pady=4)

ttk.Label(frm, text="Note (tn)").grid(row=3, column=0, sticky="w")
entry_note = ttk.Entry(frm, width=40)
entry_note.grid(row=3, column=1, padx=6, pady=4)

ttk.Label(frm, text="Save file").grid(row=4, column=0, sticky="w")
entry_file = ttk.Entry(frm, width=30)
entry_file.insert(0, "upi_qr.png")
entry_file.grid(row=4, column=1, sticky="w", padx=(6,0))
ttk.Button(frm, text="Browse", command=browse_file).grid(row=4, column=2, padx=6)

btn = ttk.Button(frm, text="Generate QR", command=on_generate)
btn.grid(row=5, column=0, columnspan=3, pady=12)

root.mainloop()
