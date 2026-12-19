
import os
import logging
import ipaddress
import requests

from flask import Flask, request, render_template_string

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

STYLE = """
<style>
* {
    box-sizing: border-box;
}

body {
    margin: 0;
    min-height: 100vh;
    background: #555555;
    color: white;
    font-family: Arial, sans-serif;
    overflow-x: hidden;
}

/* CHU NGUYEN BAO NAM */
.floating {
    position: fixed;
    z-index: 1;
    color: #00ff55;
    opacity: .65;
    font-size: 13px;
    font-weight: bold;
    text-shadow: 0 0 8px #00ff55;
    pointer-events: none;
    white-space: nowrap;
    animation: float 5s infinite alternate ease-in-out;
}

@keyframes float {
    from {
        transform: translateY(0) rotate(-5deg);
    }
    to {
        transform: translateY(-35px) rotate(5deg);
    }
}

/* TUYET ROI */
.snow {
    position: fixed;
    inset: 0;
    z-index: 0;
    pointer-events: none;
    background-image:
        radial-gradient(4px 4px at 20px 30px, white 99%, transparent),
        radial-gradient(3px 3px at 80px 120px, white 99%, transparent),
        radial-gradient(4px 4px at 150px 80px, white 99%, transparent),
        radial-gradient(3px 3px at 220px 180px, white 99%, transparent),
        radial-gradient(4px 4px at 40px 200px, white 99%, transparent),
        radial-gradient(3px 3px at 180px 40px, white 99%, transparent),
        radial-gradient(4px 4px at 250px 100px, white 99%, transparent);
    background-size: 300px 300px;
    animation: snowfall 10s linear infinite;
}

@keyframes snowfall {
    from {
        background-position: 0 -300px;
    }
    to {
        background-position: 100px 300px;
    }
}

/* MUA ROI NHE */
.rain {
    position: fixed;
    inset: 0;
    z-index: 0;
    pointer-events: none;
    opacity: .12;
    background-image: repeating-linear-gradient(
        100deg,
        transparent 0px,
        transparent 35px,
        rgba(210, 225, 255, .6) 36px,
        transparent 37px
    );
    background-size: 80px 140px;
    animation: rainfall 2.5s linear infinite;
}

@keyframes rainfall {
    from {
        background-position: 0 0;
    }
    to {
        background-position: -20px 140px;
    }
}

/* KHUNG NOI DUNG */
.container {
    position: relative;
    z-index: 2;
    width: 90%;
    max-width: 440px;
    margin: 100px auto;
    padding: 25px;
    background: rgba(30, 30, 30, .90);
    border: 1px solid #00cc44;
    border-radius: 14px;
    text-align: center;
}

h1, h2 {
    color: red;
    text-shadow: 0 0 10px red;
}

h1 {
    font-size: 25px;
}

p {
    line-height: 1.6;
}

input[type=checkbox] {
    transform: scale(1.2);
}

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
    cursor: pointer;
}

.result {
    text-align: left;
    overflow-wrap: anywhere;
    line-height: 1.9;
}

a {
    color: #00ff55;
}
</style>
"""

# 15 chu Nguyen Bao Nam
FLOATING = "".join(
    f'<div class="floating" style="top:{(i*31)%90}%;left:{(i*37)%85}%;animation-delay:{i*0.4}s;">NGUYEN BAO NAM</div>'
    for i in range(1, 16)
)

HOME = """
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DEVICE NGUYEN BAO NAM</title>
""" + STYLE + """
</head>
<body>

<div class="rain"></div>
<div class="snow"></div>
""" + FLOATING + """

<div class="container">
    <h1>DEVICE NGUYEN BAO NAM</h1>

    <p>Trang lấy tool của Nguyen Bao Nam.</p>

    <form action="/lookup" method="POST">
        <p>
            <label>
                <input type="checkbox" name="consent" value="yes" required>
                Ấn để lấy tool ngon Nguyen Bao Nam^^.
            </label>
        </p>

        <button type="submit">Lấy tool</button>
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
<title>DEVICE NGUYEN BAO NAM</title>
""" + STYLE + """
</head>
<body>

<div class="rain"></div>
<div class="snow"></div>
""" + FLOATING + """

<div class="container">
    <h2>DEVICE NGUYEN BAO NAM</h2>

    <div class="result">
        <p><b>IP:</b> {{ ip }}</p>
        <p><b>Thành phố:</b> {{ city }}</p>
        <p><b>Khu vực:</b> {{ region }}</p>
        <p><b>Quốc gia:</b> {{ country }}</p>
        <p><b>Nhà mạng:</b> {{ isp }}</p>
        <p><b>Trạng thái:</b> {{ status }}</p>
    </div>

    <p>Cảm Ơn Quý Khách Đã Tặng Ip cho mình.</p>

    <a href="/">Quay lại</a>
</div>

</body>
</html>
"""


def get_public_ip():
    raw_ip = request.headers.get(
        "CF-Connecting-IP", ""
    ).strip()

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
        return "Bạn cần đồng ý trước khi lấy tool.", 400

    ip = get_public_ip()

    if not ip:
        app.logger.warning(
            "Không tìm thấy IP công khai. REMOTE_ADDR=%s CF_CONNECTING_IP=%s",
            request.remote_addr,
            request.headers.get("CF-Connecting-IP")
        )

        return render_template_string(
            RESULT,
            ip="Không nhận được IP công khai",
            city="Ẩn danh(chỉ Nguyen Bao Nam thấy)",
            region="Ẩn danh(chỉ Nguyen Bao Nam thấy)",
            country="Viet Nam",
            isp="Chưa tra cứu",
            status="Không lấy được IP"
        )

    app.logger.info("IP đã đồng ý kiểm tra: %s", ip)

    city = "Ẩn danh(chỉ Nguyen Bao Nam thấy)"
    region = "Ẩn danh(chỉ Nguyen Bao Nam thấy)"
    country = "Viet Nam"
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

            city = data.get("city") or "Thôn tin ẩn danh"
            region = data.get("region") or "Thông tin ẩn danh"
            country = data.get("country") or "Viet Nam"

            connection = data.get("connection") or {}
            isp = connection.get("isp") or "Không có dữ liệu"

        else:
            status = data.get(
                "message",
                "API không tra cứu được IP"
            )

    except requests.RequestException as error:
        app.logger.warning("Lỗi API tra cứu IP: %s", error)
        status = "Thằng ngu bị tao lấy ip"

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
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
