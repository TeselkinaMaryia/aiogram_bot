import os

TOKEN = os.getenv("TOKEN", "ЗАГЛУШКА")

admin_str = os.getenv("admin", "0")
admin = int(admin_str) if admin_str.isdigit() else 0
