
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
            background: #000;
            color: red;
            font-family: Arial, sans-serif;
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

        h2, p, label {
            color: red;
        }

        button {
            background: red;
            color: black;
            border: none;
            padding: 12px 25px;
            border-radius: 8px;
            font-weight: bold;
            cursor: pointer;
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
            from {
                transform: translate(0, 0) rotate(-10deg);
            }
            to {
                transform: translate(35px, 45px) rotate(10deg);
            }
        }
    </style>
    </head>

    <body>

        <span class="floating" style="top:8%;left:5%">
            Nguyen Bao Nam
        </span>

        <span class="floating" style="top:20%;right:5%;animation-delay:1s">
            Nguyen Bao Nam
        </span>

        <span class="floating" style="top:45%;left:3%;animation-delay:2s">
            Nguyen Bao Nam
        </span>

        <span class="floating" style="top:70%;right:5%;animation-delay:3s">
            Nguyen Bao Nam
        </span>

        <span class="floating" style="bottom:8%;left:15%;animation-delay:2s">
            Nguyen Bao Nam
        </span>

        <span class="floating" style="top:85%;right:20%;animation-delay:4s">
            Nguyen Bao Nam
        </span>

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

    ip = ""

    forwarded = request.headers.get("X-Forwarded-For", "")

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

    if not ip:
        error = "Không xác định được IP công khai."

    else:
        try:
            response = requests.get(
                f"https://ipwho.is/{ip}",
                timeout=15
            )

            print("API STATUS:", response.status_code, flush=True)

            if response.status_code == 429:
                error = "API đã hết lượt tra cứu."

            else:
                response.raise_for_status()
                data = response.json()

                if data.get("success") is True:
                    city = data.get("city") or city
                    region = data.get("region") or region
                    country = data.get("country") or country

                    connection = data.get("connection") or {}
                    isp = connection.get("isp") or isp

                else:
                    error = data.get("message", "API không trả dữ liệu.")

        except requests.RequestException as e:
            error = str(e)

        except ValueError:
            error = "API trả dữ liệu không hợp lệ."

    print("IP:", ip or "Không rõ", flush=True)
    print("Thành phố:", city, flush=True)
    print("Khu vực:", region, flush=True)
    print("Quốc gia:", country, flush=True)
    print("Nhà mạng:", isp, flush=True)
    print("Lỗi:", error, flush=True)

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

        p {{
            color: red;
        }}

        a {{
            color: #00ff44;
        }}
    </style>
    </head>
    <body>
        <div class="result">
            <h2>KẾT QUẢ KIỂM TRA</h2>
            <p>IP: {escape(ip or 'Không rõ')}</p>
            <p>Thành phố: {escape(city)}</p>
            <p>Khu vực: {escape(region)}</p>
            <p>Quốc gia: {escape(country)}</p>
            <p>Nhà mạng: {escape(isp)}</p>
            <p>Lỗi: {escape(error or 'Không có')}</p>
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
