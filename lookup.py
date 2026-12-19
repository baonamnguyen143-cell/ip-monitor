import requests

ip = input("Nhap IP: ").strip()

try:
    r = requests.get(
        f"https://ipinfo.io/{ip}/json",
        timeout=15
    )
    r.raise_for_status()
    data = r.json()

    print("\n--- KET QUA TRA CUU ---")
    print("IP:", data.get("ip"))
    print("Thanh pho:", data.get("city"))
    print("Tinh:", data.get("region"))
    print("Quoc gia:", data.get("country"))
    print("Nha mang / To chuc:", data.get("org"))
    print("Mui gio:", data.get("timezone"))

except Exception as e:
    print("Loi tra cuu:", e)
