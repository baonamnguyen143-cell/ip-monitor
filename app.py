
import os
import ipaddress
import requests
from flask import Flask, request
from html import escape

app = Flask(__name__)

@app.route("/")
def home():
    return """
    <h2>Kiểm tra IP và vị trí</h2>
    <p>Chỉ kiểm tra sau khi bạn đồng ý.</p>
    <form method="POST" action="/lookup">
        <label>
            <input type="checkbox" name="consent"
                   value="yes" required>
            Tôi đồng ý kiểm tra IP của mình.
        </label>
        <br><br>
        <button type="submit">Kiểm tra</button>
    </form>
    """

@app.route("/lookup", methods=["POST"])
def lookup():
    if request.form.get("consent") != "yes":
        return "Chưa đồng ý.", 400

    forwarded = request.headers.get("X-Forwarded-For", "")
    ip = forwarded.split(",")[0].strip() if forwarded else ""

    try:
        parsed = ipaddress.ip_address(ip)
        if not parsed.is_global:
            ip = ""
    except ValueError:
        ip = ""

    if not ip:
        ip = request.remote_addr or "Không xác định"

    city = region = country = isp = "Không rõ"
    latitude = longitude = "Không rõ"

    try:
        response = requests.get(
            f"https://ipwho.is/{ip}",
            timeout=10
        )
        data = response.json()

        if data.get("success"):
            city = data.get("city") or city
            region = data.get("region") or region
            country = data.get("country") or country
            latitude = data.get("latitude") or latitude
            longitude = data.get("longitude") or longitude
            isp = data.get("connection", {}).get("isp") or isp

    except Exception as e:
        print("Lỗi tra cứu:", str(e), flush=True)

    print("IP:", ip, flush=True)
    print("Thành phố:", city, flush=True)
    print("Khu vực:", region, flush=True)
    print("Quốc gia:", country, flush=True)

    return f"""
    <h2>Kết quả kiểm tra</h2>
    <p>IP: {escape(ip)}</p>
    <p>Thành phố: {escape(city)}</p>
    <p>Khu vực: {escape(region)}</p>
    <p>Quốc gia: {escape(country)}</p>
    <p>Nhà mạng: {escape(isp)}</p>
    <p>Vĩ độ: {latitude}</p>
    <p>Kinh độ: {longitude}</p>
    <a href="/">Quay lại</a>
    """

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
