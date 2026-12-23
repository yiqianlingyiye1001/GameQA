from src.app.backend.database import SessionLocal
from src.app.backend.services import auth_service, gacha_service

db = SessionLocal()

# 测注册+登录
ok, msg, user = auth_service.register(db, "test_user", "123456")
print("注册:", ok, msg, user.user_id if user else None)

ok, msg, token = auth_service.login(db, "test_user", "123456")
print("登录:", ok, msg, token[:30] if token else None)

# 测抽卡
result = gacha_service.do_draw(db, user.user_id, "character", 1, request_id="test-rid-1")
print("抽卡:", result)

db.close()