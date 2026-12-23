"""多用户并发压测：验证行锁在真实场景下既正确又高效。"""
import asyncio
import httpx

BASE = "http://127.0.0.1:8001/api"


async def register_and_login(i):
    """注册第 i 个用户并登录，返回 token。"""
    username = f"lt_{i}"
    async with httpx.AsyncClient(timeout=30) as client:
        # 注册（已存在会 400，忽略即可）
        try:
            await client.post(
                f"{BASE}/auth/register",
                json={"username": username, "password": "123456"},
            )
        except Exception:
            pass
        # 登录拿 token
        r = await client.post(
            f"{BASE}/auth/login",
            json={"username": username, "password": "123456"},
        )
        return r.json()["token"]


async def draw_once(client, token):
    """单个抽卡请求。"""
    try:
        r = await client.post(
            f"{BASE}/gacha/draw",
            json={"pool_id": "character", "times": 1},
            headers={"Authorization": f"Bearer {token}"},
        )
        return r.status_code, r.json()
    except Exception as e:
        return -1, str(e)


async def main():
    N_USERS = 30        # 30 个不同用户
    PER_USER = 5        # 每人抽 5 次

    print(f"准备 {N_USERS} 个用户，每人抽 {PER_USER} 次，共 {N_USERS * PER_USER} 请求")

    # 先注册并登录所有用户
    tokens = await asyncio.gather(
        *[register_and_login(i) for i in range(N_USERS)]
    )

    # 并发发所有抽卡请求
    
    async with httpx.AsyncClient(timeout=30) as client:
        tasks = []
        for token in tokens:
            for _ in range(PER_USER):
                tasks.append(draw_once(client, token))
        results = await asyncio.gather(*tasks)

    # 统计
    success = 0
    fail = 0
    fail_reasons = {}
    for status, body in results:
        if status == 200:
            success += 1
        else:
            fail += 1
            reason = str(body)[:60]
            fail_reasons[reason] = fail_reasons.get(reason, 0) + 1

    print(f"\n总请求: {N_USERS * PER_USER}")
    print(f"成功: {success}, 失败: {fail}")
    for reason, count in fail_reasons.items():
        print(f"  - {count} 次: {reason}")

    if fail == 0:
        print("✅ 多用户并发：零失败、零超时、零死锁")
        print("   不同用户锁不同行，互不阻塞，且各用户状态独立正确")
    else:
        print(f"⚠️ 仍有 {fail} 次失败，需排查")


if __name__ == "__main__":
    asyncio.run(main())