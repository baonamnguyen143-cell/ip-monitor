import os
from flask import Flask, request

app = Flask(__name__)

PAGE = """
<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Kiểm tra địa chỉ IP</title>
</head>
<body>
<h2>Kiểm tra địa chỉ IP của bạn</h2>
<p>Trang sẽ hiển thị IP kết nối của bạn sau khi bạn đồng ý.</p>
<form method="POST" action="/lookup">
<label>
<input type="checkbox" name="consent" value="yes" required>
Tôi đồng ý xem địa chỉ IP của mình.
</label>
<br><br>
<button type="submit">Xem IP của tôi</button>
</form>
</body>
</html>
"""

@app.route("/")
def home():
    return PAGE

@app.route("/lookup", methods=["POST"])
def lookup():
    if request.form.get("consent") != "yes":
        return "Bạn chưa đồng ý.", 400

    ip = (
        request.headers.get("CF-Connecting-IP")
        or request.headers.get("True-Client-IP")
        or request.remote_addr
    )


print("IP da dong y kiem tra:", ip, flush=True)
return f"""
    <h2>Địa chỉ IP kết nối của bạn:</h2>
    <h3>{ip}</h3>
    <a href="/">Quay lại</a>
    """

if __name__ == "__main__":
    import os
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
