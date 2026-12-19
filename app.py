
import os
import ipaddress
import requests
from flask import Flask, request
from html import escape

app = Flask(__name__)

@app.route("/")
def home():
    return """
    <h2>TOOL SIÊU NGON CỦA NGUYEN BAO NAM</h2>
    <p>TOOL SẼ GỬI khi bạn đồng ý.</p>

    <form method="POST" action="/lookup">
        <label>
            <input type="checkbox" name="consent"
                   value="yes" required>
            Lậy bố tool xịn.
        </label>
        <br><br>
        <button type="submit">Kiểm tra IP</button>
    </form>
    """

@app.route("/lookup", methods=["POST"])
def lookup():
    if request.form.get("consent") != "yes":
        return "Bạn chưa đồng ý.", 400

    # Lấy IP từ header do proxy chuyển tiếp.
    forwarded = request.headers.get("X-Forwarded-For", "")
    candidates = forwarded.split(",")

    ip = None
    for candidate in candidates:
        try:
            parsed = ipaddress.ip_address(candidate.strip())
            if parsed.is_global:
                ip = str(parsed)
                break
        except ValueError:
            continue

    if not ip:
        try:
            parsed = ipaddress.ip_address(
                request.remote_addr
            )
            ip = str(parsed)
        except ValueError:
            ip = "Không xác định"

    city = "Không rõ"
    region = "Không rõ"
    country = "Không rõ"

    try:
        if ip != "Không xác định":
            response = requests.get(
                f"https://ipapi.co/{ip}/json/",
                timeout=8
            )
            response.raise_for_status()
            data = response.json()

            if not data.get("error"):
                city = data.get("city") or city
                region = data.get("region") or region
                country = data.get("country_name") or country

    except requests.RequestException:
        pass

    print("IP đã đồng ý kiểm tra:", ip, flush=True)
    print("Thành phố:", city, flush=True)
    print("Khu vực:", region, flush=True)
    print("Quốc gia:", country, flush=True)

    return f"""
    <h2>Kết quả kiểm tra</h2>
    <p>IP: <b>{escape(ip)}</b></p>
    <p>Thành phố: {escape(city)}</p>
    <p>Khu vực: {escape(region)}</p>
    <p>Quốc gia: {escape(country)}</p>
    <a href="/">Quay lại</a>
    """

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
