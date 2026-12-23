from src.app.backend.auth.jwt_utils import create_token, decode_token
from src.app.backend.auth.password import hash_password, verify_password

# 测试 JWT
token = create_token(user_id=1, role_code="admin")
print("token:", token[:30], "...")
print("解码:", decode_token(token))

# 测试密码
h = hash_password("123456")
print("hash:", h[:30], "...")
print("校验正确密码:", verify_password("123456", h))
print("校验错误密码:", verify_password("wrong", h))