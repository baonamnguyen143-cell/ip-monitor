
from flask import Flask, request, render_template_string
import requests
import ipaddress
import html
import logging

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

STYLE = """
<style>
* { box-sizing: border-box; }
body {
    margin: 0;
    min-height: 100vh;
    background: #000;
    color: white;
    font-family: Arial, sans-serif;
    overflow-x: hidden;
}
.floating {
    position: fixed;
    color: #00ff55;
    opacity: .45;
    font-size: 14px;
    pointer-events: none;
    animation: float 8s infinite alternate ease-in-out;
}
@keyframes float {
    from { transform: translateY(0); }
    to { transform: translateY(-35px); }
}
.container {
    position: relative;
    z-index: 2;
    width: 90%;
    max-width: 440px;
    margin: 100px auto;
    padding: 25px;
    background: #101010;
    border: 1px solid #00cc44;
    border-radius: 14px;
    text-align: center;
}
h1, h2 { color: red; }
p { line-height: 1.6; }
input[type=checkbox] { transform: scale(1.2); }
button {
    width: 100%;
    padding: 13px;
    margin-top: 20px;
    border: 0;
    border-radius: 8px;
    background: #00cc44;
    color: black;
    font-size: 16px;
    font-weight: bold;
}
button:disabled { opacity: .5; }
.result {
    text-align: left;
    overflow-wrap: anywhere;
    line-height: 1.9;
}
a { color: #00ff55; }
</style>
"""

FLOATING = "".join(
    f'<div class="floating" style="top:{(i*13)%95}%;left:{(i*17)%90}%;">Nguyen Bao Nam</div>'
    for i in range(1, 15)
)

HOME = """
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>IP Monitor</title>
""" + STYLE + """
</head>
<body>
""" + FLOATING + """
<div class="container">
    <h1>IP MONITOR</h1>
    <p>Trang kiểm tra thông tin IP công khai của chính bạn.</p>

    <form action="/lookup" method="POST">
        <p>
            <label>
                <input type="checkbox" name="consent" value="yes" required>
                Tôi đồng ý kiểm tra IP của mình.
            </label>
        </p>
        <button type="submit">KIỂM TRA IP</button>
    </form>
</div>
</body>
</html>
"""

RESULT = """
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Kết quả IP</title>
""" + STYLE + """
</head>
<body>
""" + FLOATING + """
<div class="container">
    <h2>KẾT QUẢ KIỂM TRA</h2>
    <div class="result">
        <p><b>IP:</b> {{ ip }}</p>
        <p><b>Thành phố:</b> {{ city }}</p>
        <p><b>Khu vực:</b> {{ region }}</p>
        <p><b>Quốc gia:</b> {{ country }}</p>
        <p><b>Nhà mạng:</b> {{ isp }}</p>
        <p><b>Trạng thái:</b> {{ status }}</p>
    </div>
    <p>Vị trí IP chỉ mang tính ước lượng, không xác định địa chỉ nhà.</p>
    <a href="/">Quay lại</a>
</div>
</body>
</html>
"""


def get_public_ip():
    # Render/Cloudflare cung cấp header này cho IP người truy cập.
    raw_ip = request.headers.get("CF-Connecting-IP", "").strip()

    try:
        address = ipaddress.ip_address(raw_ip)
        if address.is_global:
            return str(address)
    except ValueError:
        pass

    return None


@app.route("/", methods=["GET"])
def home():
    return render_template_string(HOME)


@app.route("/lookup", methods=["POST"])
def lookup():
    if request.form.get("consent") != "yes":
        return "Bạn cần đồng ý trước khi kiểm tra IP.", 400

    ip = get_public_ip()

    if not ip:
        app.logger.warning(
            "Không tìm thấy IP công khai. REMOTE_ADDR=%s CF_CONNECTING_IP=%s",
            request.remote_addr,
            request.headers.get("CF-Connecting-IP")
        )

        return render_template_string(
            RESULT,
            ip="IP không phải địa chỉ công khai hoặc không nhận được",
            city="Chưa tra cứu",
            region="Chưa tra cứu",
            country="Chưa tra cứu",
            isp="Chưa tra cứu",
            status="Không lấy được IP công khai"
        )

    app.logger.info("IP đã đồng ý kiểm tra: %s", ip)

    city = "Chưa tra cứu"
    region = "Chưa tra cứu"
    country = "Chưa tra cứu"
    isp = "Chưa tra cứu"
    status = "Đã lấy được IP công khai"

    try:
        response = requests.get(
            f"https://ipwho.is/{ip}",
            timeout=10
        )
        response.raise_for_status()
        data = response.json()

        if data.get("success"):
            city = data.get("city") or "Không có dữ liệu"
            region = data.get("region") or "Không có dữ liệu"
            country = data.get("country") or "Không có dữ liệu"

            connection = data.get("connection") or {}
            isp = connection.get("isp") or "Không có dữ liệu"
        else:
            status = data.get("message", "API không tra cứu được IP")

    except requests.RequestException as error:
        app.logger.warning("Lỗi API tra cứu IP: %s", error)
        status = "API đang lỗi hoặc giới hạn lượt tra cứu"

    app.logger.info(
        "Kết quả: city=%s region=%s country=%s",
        city, region, country
    )

    return render_template_string(
        RESULT,
        ip=ip,
        city=city,
        region=region,
        country=country,
        isp=isp,
        status=status
    )


if __name__ == "__main__":
    import os
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
