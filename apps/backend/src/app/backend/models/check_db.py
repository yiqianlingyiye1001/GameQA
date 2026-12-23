from src.app.backend.database import engine, Base, SessionLocal
import src.app.backend.models as models

Base.metadata.create_all(bind=engine)   # 只建不存在的表（gacha_record）
print("数据库连接成功")

db = SessionLocal()
for u in db.query(models.User).limit(3).all():
    print(u.user_id, u.username, u.role_id)
db.close()