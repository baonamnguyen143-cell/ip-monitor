
import os
from flask import Flask, request
from werkzeug.middleware.proxy_fix import ProxyFix

app = Flask(__name__)

# Chỉ tin header chuyển tiếp khi đã xác nhận cấu hình proxy.
# Số proxy phải khớp với hạ tầng thực tế.
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1)

@app.route("/")
def home():
    return """
    <h2>Lấy Tool Nguyen Bao Nam</h2>
    <p>Trang sẽ hiển thị Tool của Bao Nam sau khi bạn đồng ý.</p>

    <form method="POST" action="/lookup">
        <label>
            <input type="checkbox" name="consent"
                   value="yes" required>
            Tôi đồng ý lấy tool của mình.
        </label>
        <br><br>
        <button type="submit">Xem Tool của tôi</button>
    </form>
    """

@app.route("/lookup", methods=["POST"])
def lookup():
    if request.form.get("consent") != "yes":
        return "Bạn chưa đồng ý.", 400

    ip = request.remote_addr or "Không xác định"

    print("Tool Nè Thằng lòn:", ip, flush=True)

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
