import base64
import datetime
import requests
from django.conf import settings


def format_phone_number(phone):
    """Normalize phone number to 254XXXXXXXXX format."""
    clean = "".join(filter(str.isdigit, str(phone)))
    if clean.startswith("0"):
        return "254" + clean[1:]
    elif clean.startswith("7") or clean.startswith("1"):
        return "254" + clean
    elif clean.startswith("254"):
        return clean
    return clean


def get_daraja_token():
    """Fetch OAuth bearer token from Safaricom Daraja."""
    consumer_key = getattr(settings, "MPESA_CONSUMER_KEY", "")
    consumer_secret = getattr(settings, "MPESA_CONSUMER_SECRET", "")
    env = getattr(settings, "MPESA_ENVIRONMENT", "sandbox")

    if not consumer_key or not consumer_secret:
        return None

    url = (
        "https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials"
        if env == "sandbox"
        else "https://api.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials"
    )

    try:
        res = requests.get(url, auth=(consumer_key, consumer_secret), timeout=10)
        if res.status_code == 200:
            return res.json().get("access_token")
    except Exception:
        pass
    return None


def trigger_stk_push(phone_number, amount, account_reference="DAA-DONATION", transaction_desc="Donation"):
    """
    Triggers M-Pesa Express (STK Push).
    If consumer key is not configured, provides a sandbox mock simulation.
    """
    token = get_daraja_token()
    phone = format_phone_number(phone_number)
    shortcode = getattr(settings, "MPESA_SHORTCODE", "174379")
    passkey = getattr(settings, "MPESA_PASSKEY", "")
    env = getattr(settings, "MPESA_ENVIRONMENT", "sandbox")

    if not token or not passkey:
        # Sandbox simulation fallback for testing without real credentials
        now_str = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
        return {
            "ResponseCode": "0",
            "ResponseDescription": "Success. Request accepted for processing",
            "MerchantRequestID": f"MOCK-MERCHANT-{now_str}",
            "CheckoutRequestID": f"ws_CO_{now_str}_MOCK",
            "CustomerMessage": "STK Push simulated (Demo Mode). Please enter PIN on demo phone.",
        }

    timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    password = base64.b64encode(f"{shortcode}{passkey}{timestamp}".encode()).decode("utf-8")

    stk_url = (
        "https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest"
        if env == "sandbox"
        else "https://api.safaricom.co.ke/mpesa/stkpush/v1/processrequest"
    )

    payload = {
        "BusinessShortCode": shortcode,
        "Password": password,
        "Timestamp": timestamp,
        "TransactionType": "CustomerPayBillOnline",
        "Amount": int(amount),
        "PartyA": phone,
        "PartyB": shortcode,
        "PhoneNumber": phone,
        "CallBackURL": getattr(settings, "MPESA_CALLBACK_URL", "https://dreamsaliveafrica.org/api/mpesa/callback/"),
        "AccountReference": str(account_reference)[:12],
        "TransactionDesc": str(transaction_desc)[:12],
    }

    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    try:
        response = requests.post(stk_url, json=payload, headers=headers, timeout=15)
        return response.json()
    except Exception as e:
        return {"ResponseCode": "1", "CustomerMessage": f"Connection error: {str(e)}"}
