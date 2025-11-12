"""
qr_generator.py
Generate QR codes for phone, sms, vCard (contact/address), UPI, wifi, geo, url, or plain text.

Dependencies:
    pip install qrcode[pil] pillow

Usage:
    python qr_generator.py
    (or import the functions and call generate_qr_payload / generate_qr as needed)
"""

import qrcode
from qrcode.constants import ERROR_CORRECT_L
import os

def generate_qr(payload: str, filename: str,
                error_correction=ERROR_CORRECT_L,
                box_size: int = 10, border: int = 4,
                fit: bool = True) -> str:
    """
    Generates a PNG QR code for the given payload string.
    Returns the path to the saved file.
    """
    qr = qrcode.QRCode(
        error_correction=error_correction,
        box_size=box_size,
        border=border,
    )
    qr.add_data(payload)
    qr.make(fit=fit)
    img = qr.make_image(fill_color="black", back_color="white")
    # Ensure directory exists
    os.makedirs(os.path.dirname(filename) or ".", exist_ok=True)
    if not filename.lower().endswith(".png"):
        filename += ".png"
    img.save(filename)
    return filename

# --- Helpers to build common payload types ---

def payload_tel(phone_number: str) -> str:
    """Phone call payload. Example: tel:+911234567890"""
    phone = phone_number.strip()
    if not phone.startswith("tel:"):
        return f"tel:{phone}"
    return phone

def payload_sms(phone_number: str, message: str = "") -> str:
    """SMS payload. Format: SMSTO:+911234567890:Your message"""
    phone = phone_number.strip()
    # Many QR readers accept "SMSTO:number:message" or "sms:number?body=message"
    return f"SMSTO:{phone}:{message}"

def payload_url(url: str) -> str:
    u = url.strip()
    if not (u.startswith("http://") or u.startswith("https://")):
        u = "https://" + u
    return u

def payload_geo(latitude: float, longitude: float, label: str = "") -> str:
    """Geo coordinates: geo:lat,long?q=lat,long(label) or geo:lat,long"""
    if label:
        # Some readers parse the query part
        return f"geo:{latitude},{longitude}?q={latitude},{longitude}({label})"
    return f"geo:{latitude},{longitude}"

def payload_wifi(ssid: str, auth: str = "WPA", password: str = "", hidden: bool = False) -> str:
    """
    Wi-Fi QR format (common): WIFI:T:WPA;S:SSID;P:password;H:true;;
    auth can be WEP, WPA, nopass
    """
    hidden_flag = "true" if hidden else "false"
    return f"WIFI:T:{auth};S:{ssid};P:{password};H:{hidden_flag};"

def payload_vcard(name: str = "", phone: str = "", email: str = "", street: str = "",
                  city: str = "", region: str = "", postcode: str = "", country: str = "") -> str:
    """
    Build a vCard 3.0 string (contact with address).
    Many readers support vCard or MECARD.
    """
    lines = [
        "BEGIN:VCARD",
        "VERSION:3.0",
    ]
    if name:
        lines.append(f"N:{name}")  # Family;Given;Middle;Prefix;Suffix (simple)
        lines.append(f"FN:{name}")
    if phone:
        lines.append(f"TEL;TYPE=CELL:{phone}")
    if email:
        lines.append(f"EMAIL;TYPE=INTERNET:{email}")
    if any([street, city, region, postcode, country]):
        adr = f"{street};{city};{region};{postcode};{country}"
        # vCard ADR format: PO Box;Extended;Street;City;Region;Postal Code;Country
        lines.append(f"ADR;TYPE=HOME:;;{street};{city};{region};{postcode};{country}")
    lines.append("END:VCARD")
    return "\n".join(lines)

def payload_upi(payee_vpa: str, payee_name: str = None, amount: float = None,
                txn_ref: str = None, note: str = None, currency: str = "INR") -> str:
    """
    UPI URI format:
    upi://pay?pa=<vpa>&pn=<name>&am=<amount>&tn=<note>&tr=<txn_ref>&cu=INR
    Only pa (payee address) is required for many apps; others are optional.
    Example:
      upi://pay?pa=someone@bank&pn=ReceiverName&am=10.50&cu=INR&tn=For%20coffee
    """
    # Start building query parameters
    params = []
    pa = payee_vpa.strip()
    params.append(f"pa={pa}")
    if payee_name:
        params.append(f"pn={url_encode_safe(payee_name)}")
    if amount is not None:
        # Format amount with 2 decimal places
        params.append(f"am={format(amount, '.2f')}")
    if note:
        params.append(f"tn={url_encode_safe(note)}")
    if txn_ref:
        params.append(f"tr={url_encode_safe(txn_ref)}")
    if currency:
        params.append(f"cu={currency}")
    return "upi://pay?" + "&".join(params)

# small helper for UPI parameter encoding (very simple, spaces -> %20, others safe)
def url_encode_safe(s: str) -> str:
    # use urllib.parse.quote for robust encoding
    from urllib.parse import quote
    return quote(s, safe='')

# --- Example / demo usage ---
if __name__ == "__main__":
    # Generate QR for a phone number
    f1 = generate_qr(payload_tel("+911234567890"), "output/phone_call.png")
    print("Saved:", f1)

    # Generate QR for sending an SMS
    f2 = generate_qr(payload_sms("+911234567890", "Hello from QR!"), "output/sms.png")
    print("Saved:", f2)

    # Generate vCard contact (name + phone + address)
    vcard = payload_vcard(
        name="Rahul Sharma",
        phone="+911234567890",
        email="rahul@example.com",
        street="12 MG Road",
        city="Mumbai",
        region="Maharashtra",
        postcode="400001",
        country="India"
    )
    f3 = generate_qr(vcard, "output/contact_vcard.png")
    print("Saved:", f3)

    # Generate UPI payment QR (example)
    upi = payload_upi(payee_vpa="someone@upi", payee_name="Shop ABC", amount=250.00, note="Order 1234", txn_ref="ORD1234")
    f4 = generate_qr(upi, "output/upi_payment.png")
    print("Saved:", f4)

    # Generate WiFi QR (so phones can join)
    wifi = payload_wifi(ssid="MyHomeWiFi", auth="WPA", password="SuperSecretPassword")
    f5 = generate_qr(wifi, "output/wifi.png")
    print("Saved:", f5)

    # Generate geo location QR
    geo = payload_geo(19.0760, 72.8777, "Mumbai")
    f6 = generate_qr(geo, "output/geo_mumbai.png")
    print("Saved:", f6)

    # Generate URL QR
    f7 = generate_qr(payload_url("example.com"), "output/example_url.png")
    print("Saved:", f7)

    # Plain text QR
    f8 = generate_qr("This is a sample note stored in a QR code.", "output/plain_text.png")
    print("Saved:", f8)

    print("All example QR codes generated in the 'output' folder.")
