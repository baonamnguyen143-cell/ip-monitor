import os
from flask import Flask, request

app = Flask(__name__)

@app.route("/")
def home():
    return """
    <h2>Tool Nguyen Bao Nam</h2>
    <p>Trang sẽ hiển thị Tool kết nối sau khi bạn đồng ý.</p>
    <form method="POST" action="/lookup">
        <label>
            <input type="checkbox" name="consent" value="yes" required>
            Tôi đồng ý lấy tool của Bao Nam.
        </label>
        <br><br>
        <button type="submit">Xem Tool của Bao Nam</button>
    </form>
    """

@app.route("/lookup", methods=["POST"])
def lookup():
    if request.form.get("consent") != "yes":
        return "Bạn chưa đồng ý.", 400

    ip = request.remote_addr

    print("Tool nè tk ngu:", ip, flush=True)

    return f"""
    <h2>Địa chỉ IP kết nối của bạn:</h2>
    <h3>{ip}</h3>
    <a href="/">Quay lại</a>
    """

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )
