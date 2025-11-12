import qrcode

def generate_upi_qr(upi_id, payee_name=None, amount=None, note=None, filename="upi_qr.png"):
    """
    Generates a UPI payment QR code PNG file.
    Only 'upi_id' is required. Others are optional.
    """

    # Build UPI URL
    upi_url = f"upi://pay?pa={upi_id}"

    if payee_name:
        from urllib.parse import quote
        upi_url += f"&pn={quote(payee_name)}"
    if amount:
        upi_url += f"&am={amount}"
    if note:
        from urllib.parse import quote
        upi_url += f"&tn={quote(note)}"

    upi_url += "&cu=INR"  # Currency

    # Generate QR
    qr = qrcode.make(upi_url)
    qr.save(filename)

    print(f"✅ UPI QR generated and saved as: {filename}")


# --------- Example Usage ---------
# Change these values as per your need
generate_upi_qr(
    upi_id="username@upi",     # Your UPI ID
    payee_name="Shop XYZ",     # Optional
    amount=150,                # Optional
    note="Payment",            # Optional
    filename="my_upi_qr.png"
)
