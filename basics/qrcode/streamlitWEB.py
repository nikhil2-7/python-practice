# upi_qr_streamlit.py
"""
Streamlit web app to generate UPI payment QR codes.
Dependencies:
    pip install streamlit qrcode[pil] pillow
Run:
    streamlit run upi_qr_streamlit.py
"""

import streamlit as st
import qrcode
from urllib.parse import quote
from io import BytesIO
import base64

def build_upi_uri(upi_id, payee_name=None, amount=None, note=None, currency="INR"):
    if not upi_id:
        raise ValueError("UPI ID is required")
    params = [f"pa={upi_id}"]
    if payee_name:
        params.append(f"pn={quote(payee_name)}")
    if amount:
        try:
            am = float(amount)
            params.append(f"am={format(am, '.2f')}")
        except ValueError:
            params.append(f"am={quote(amount)}")
    if note:
        params.append(f"tn={quote(note)}")
    if currency:
        params.append(f"cu={currency}")
    return "upi://pay?" + "&".join(params)

def generate_qr_bytes(uri, box_size=10, border=4):
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,
                       box_size=box_size, border=border)
    qr.add_data(uri)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf

st.set_page_config(page_title="UPI QR Generator", layout="centered")

st.title("UPI QR Generator")
st.write("Enter UPI details and generate a QR code that apps like GooglePay/PhonePe can scan.")

with st.form("upi_form"):
    upi_id = st.text_input("UPI ID (pa) (e.g. username@bank)", help="VPA / UPI ID is required")
    pn = st.text_input("Payee Name (pn) (optional)")
    am = st.text_input("Amount (am) (optional, numeric)")
    tn = st.text_input("Note / Transaction Note (tn) (optional)")
    submitted = st.form_submit_button("Generate QR")

if submitted:
    if not upi_id.strip():
        st.error("Please enter a UPI ID (pa).")
    else:
        try:
            uri = build_upi_uri(upi_id.strip(), payee_name=pn or None, amount=am or None, note=tn or None)
            buf = generate_qr_bytes(uri)
            st.success("QR generated — scan with any UPI app.")
            st.image(buf, caption="UPI QR Code", use_column_width=False)

            # Provide a download link
            b64 = base64.b64encode(buf.getvalue()).decode()
            href = f'<a href="data:file/png;base64,{b64}" download="upi_qr.png">Download QR as PNG</a>'
            st.markdown(href, unsafe_allow_html=True)

            st.write("UPI URI (for debugging):")
            st.code(uri)
        except Exception as e:
            st.error(f"Error: {e}")



# to run above code use command prompt/terminal:
# streamlit run upi_qr_streamlit.py 
# This will open a local web server and you can access the app in your browser.
# Note: Make sure you have streamlit and qrcode installed in your Python environment.
# pip install streamlit qrcode[pil] pillow  , pip install qrcode[pil]
# in command prompt # streamlit run d:/python-practice/basics/qrcode/streamlitWEB.py