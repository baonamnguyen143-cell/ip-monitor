import os
from flask import Flask, request
from datetime import datetime
import requests

app = Flask(__name__)

@app.route("/")
def home():
    return """
    <h2>KIEM TRA IP</h2>
    <p>Trang nay se ghi nhan IP cong khai
    va thong tin mang neu ban dong y.</p>
    <form action="/lookup" method="post">
        <button type="submit">Dong y va tiep tuc</button>
    </form>
    """

@app.route("/lookup", methods=["POST"])
def lookup():
    ip = request.remote_addr

    print("\n========== IP MOI ==========", flush=True)
    print("IP:", ip, flush=True)

    try:
        response = requests.get(
            f"https://ipinfo.io/{ip}/json",
            timeout=15
        )
        response.raise_for_status()
        data = response.json()

        print("NHA MANG:", data.get("org"), flush=True)
        print("THANH PHO:", data.get("city"), flush=True)
        print("TINH:", data.get("region"), flush=True)
        print("QUOC GIA:", data.get("country"), flush=True)
        print("============================\n", flush=True)

        with open("logs.txt", "a") as f:
            f.write(
                f"{datetime.now()} | "
                f"IP: {ip} | "
                f"ISP: {data.get('org')} | "
                f"City: {data.get('city')} | "
                f"Country: {data.get('country')}\n"
            )

        return "<h2>Da kiem tra IP thanh cong!</h2>"

    except Exception as e:
        print("LOI:", e, flush=True)
        return "Khong the tra cuu IP."

if __name__ == "__main__":
    import os
app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))

