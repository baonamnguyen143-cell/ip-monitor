
import os
import ipaddress
import requests
from flask import Flask, request
from html import escape

app = Flask(__name__)

@app.route("/")
def home():
    return """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Nguyen Bao Nam</title>
<style>
body {
    margin: 0;
    min-height: 100vh;
    background: black;
    color: red;
    font-family: Arial;
    display: flex;
    justify-content: center;
    align-items: center;
    text-align: center;
    overflow: hidden;
}
.container {
    position: relative;
    z-index: 2;
    padding: 25px;
    border: 1px solid red;
    border-radius: 15px;
    background: #080808;
    box-shadow: 0 0 20px red;
    width: 80%;
    max-width: 400px;
}
h2, p, label { color: red; }
button {
    background: red;
    color: black;
    border: none;
    padding: 12px 25px;
    border-radius: 8px;
    font-weight: bold;
}
.floating {
    position: fixed;
    color: #00ff44;
    font-weight: bold;
    white-space: nowrap;
    pointer-events: none;
    text-shadow: 0 0 10px #00ff44;
    animation: fly 7s ease-in-out infinite alternate;
}
@keyframes fly {
    from { transform: translate(0,0) rotate(-10deg); }
    to { transform: translate(35px,45px) rotate(10deg); }
}
</style>
</head>
<body>
<span class="floating" style="top:8%;left:5%">Nguyen Bao Nam</span>
<span class="floating" style="top:20%;right:5%">Nguyen Bao Nam</span>
<span class="floating" style="top:45%;left:3%">Nguyen Bao Nam</span>
<span class="floating" style="top:70%;right:5%">Nguyen Bao Nam</span>
<span class="floating" style="bottom:8%;left:15%">Nguyen Bao Nam</span>
<span class="floating" style="top:85%;right:20%">Nguyen Bao Nam</span>

<div class="container">
    <h2>NGUYEN BAO NAM</h2>
    <p>KIỂM TRA IP</p>
    <form method="POST" action="/lookup">
        <label>
            <input type="checkbox" name="consent"
                   value="yes" required>
            Tôi đồng ý kiểm tra IP của mình.
        </label>
        <br><br>
        <button type="submit">KIỂM TRA</button>
    </form>
</div>
</body>
</html>
"""


@app.route("/lookup", methods=["POST"])
def lookup():
    if request.form.get("consent") != "yes":
        return "Bạn chưa đồng ý.", 400

    # IP trực tiếp của kết nối đến ứng dụng.
    # Không tin X-Forwarded-For từ khách truy cập
    # nếu chưa xác minh proxy đáng tin cậy.
    ip = request.remote_addr or "Không xác định"

    city = "Chưa tra cứu"
    region = "Chưa tra cứu"
    country = "Chưa tra cứu"
    isp = "Chưa tra cứu"

    # Chỉ tra cứu nếu IP là địa chỉ công khai.
    try:
        parsed = ipaddress.ip_address(ip)
        if parsed.is_global:
            try:
                response = requests.get(
                    f"https://ipwho.is/{ip}",
                    timeout=10
                )
                data = response.json()

                if data.get("success") is True:
                    city = data.get("city") or city
                    region = data.get("region") or region
                    country = data.get("country") or country
                    isp = (
                        (data.get("connection") or {}).get("isp")
                        or isp
                    )
                else:
                    print("API ERROR:", data, flush=True)

            except requests.RequestException as e:
                print("API ERROR:", str(e), flush=True)
        else:
            ip = "IP không phải địa chỉ công khai"

    except ValueError:
        ip = "Không xác định"

    print("IP:", ip, flush=True)
    print("Thành phố:", city, flush=True)
    print("Khu vực:", region, flush=True)
    print("Quốc gia:", country, flush=True)

    return f"""
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body {{
    background: black;
    color: red;
    font-family: Arial;
    text-align: center;
    padding: 30px 15px;
}}
.result {{
    border: 1px solid red;
    border-radius: 15px;
    padding: 25px;
    max-width: 400px;
    margin: 50px auto;
    box-shadow: 0 0 20px red;
}}
a {{ color: #00ff44; }}
</style>
</head>
<body>
<div class="result">
    <h2>KẾT QUẢ KIỂM TRA</h2>
    <p>IP: {escape(ip)}</p>
    <p>Thành phố: {escape(city)}</p>
    <p>Khu vực: {escape(region)}</p>
    <p>Quốc gia: {escape(country)}</p>
    <p>Nhà mạng: {escape(isp)}</p>
    <p>Vị trí chỉ là ước tính theo IP.</p>
    <a href="/">QUAY LẠI</a>
</div>
</body>
</html>
"""


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
