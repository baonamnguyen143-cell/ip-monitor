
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
    <p>Người truy cập tự nguyện đồng ý trước khi kiểm tra.</p>
    <form method="POST" action="/lookup">
        <label>
            <input type="checkbox" name="consent"
                   value="yes" required>
            Tôi đồng ý kiểm tra IP của mình.
        </label>
        <br><br>
        <button type="submit">Kiểm tra IP</button>
    </form>
    """

@app.route("/lookup", methods=["POST"])
def lookup():
    if request.form.get("consent") != "yes":
        return "Bạn chưa đồng ý.", 400

    forwarded = request.headers.get("X-Forwarded-For", "")
    ip = ""

    for item in forwarded.split(","):
        try:
            candidate = ipaddress.ip_address(item.strip())
            if candidate.is_global:
                ip = str(candidate)
                break
        except ValueError:
            continue

    if not ip:
        try:
            candidate = ipaddress.ip_address(request.remote_addr)
            if candidate.is_global:
                ip = str(candidate)
        except (ValueError, TypeError):
            pass

    city = "Không có dữ liệu"
    region = "Không có dữ liệu"
    country = "Không có dữ liệu"
    isp = "Không có dữ liệu"
    error = ""

    if ip:
        try:
            response = requests.get(
                f"https://ipwho.is/{ip}",
                timeout=15
            )

            print("API STATUS:", response.status_code, flush=True)
            print("API RESPONSE:", response.text, flush=True)

            data = response.json()

            if data.get("success") is True:
                city = data.get("city") or city
                region = data.get("region") or region
                country = data.get("country") or country
                isp = data.get("connection", {}).get("isp") or isp
            else:
                error = str(data.get("message", "API không trả dữ liệu"))
                print("API ERROR:", error, flush=True)

        except Exception as e:
            error = repr(e)
            print("LOOKUP ERROR:", error, flush=True)
    else:
        error = "Không xác định được IP công khai."

    print("IP đã đồng ý kiểm tra:", ip or "Không rõ", flush=True)
    print("Thành phố:", city, flush=True)
    print("Khu vực:", region, flush=True)
    print("Quốc gia:", country, flush=True)

    return f"""
    <h2>Kết quả kiểm tra</h2>
    <p>IP: {escape(ip or 'Không rõ')}</p>
    <p>Thành phố: {escape(city)}</p>
    <p>Khu vực: {escape(region)}</p>
    <p>Quốc gia: {escape(country)}</p>
    <p>Nhà mạng: {escape(isp)}</p>
    <p>Lỗi tra cứu: {escape(error or 'Không có')}</p>
    <a href="/">Quay lại</a>
    """

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
