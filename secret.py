import os

TOKEN = os.getenv("BOT_TOKEN", "ЗАГЛУШКА")

admin_str = os.getenv("ADMIN_ID", "0")
admin = int(admin_str) if admin_str.isdigit() else 0