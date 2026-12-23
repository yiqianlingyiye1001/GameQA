# GameQA —— 游戏弱网与测试技术栈

一个以「游戏抽卡」为业务载体的质量保障项目，覆盖**可靠 UDP 传输层、弱网专项测试、HTTP 测试管理平台、高并发一致性保障**四个方向。

---

## 项目组成

| 模块 | 说明 |
|---|---|
| `rludp/` | 可靠 UDP 协议栈：分包/累积ACK/超时重传/RTT估计/去重/重排 |
| `app/core/` | 抽卡引擎：纯函数状态机（软/硬保底、大保底、定轨） |
| `app/backend/` | HTTP 测试管理平台：FastAPI MVC + JWT + MySQL |
| `tests/` | 冒烟测试 + 幂等测试 + 弱网场景矩阵测试 |

---

## 一、可靠 UDP 传输层（自研）

- 自定义 8 字节包头（magic/version/type/seq），单包 ≤1300B 规避 MTU
- 累积 ACK、超时重传 + 指数退避、SRTT/RTTVAR/RTO（RFC 6298 风格）、Karn 算法
- 接收端去重 + 乱序缓冲，保证「恰好一次、按序、完整」送达
- 连接生命周期管理：FIN 主动关闭 + 空闲超时兜底

## 二、弱网专项测试工具

- **SimLink**（确定性虚拟网络）：丢包/延迟/乱序/重复/损坏，seed 可复现，虚拟时钟
- **UDP 故障注入代理**（`rludp/proxy.py`）：真实 asyncio 中继，站在 client/server 中间注入故障
- 观测计数器：dropped / delayed / duplicated / reordered，量化故障影响
- 弱网场景矩阵测试：遍历多种故障组合，验证「恰好一次、按序、完整」传输不变量

### 核心洞察

> **传输层可靠 ≠ 业务层幂等。** 弱网下业务层超时重试会发全新请求，传输层序号去重救不了；必须由业务层 request_id 幂等键保证「同一请求只执行一次」。

## 三、HTTP 测试管理平台（FastAPI MVC）

- **MVC 分层**：Model(ORM) / View(Pydantic schema) / Controller(薄路由) / Service(业务)
- **鉴权**：JWT 签发与校验 + bcrypt 密码哈希 + 依赖注入鉴权
- **持久化**：SQLAlchemy + pymysql + MySQL（user / user_role / gacha_record / user_gacha_state）
- **前端**：Vue3（gacha.vue 抽卡页 / test.vue 测试页），axios 统一请求层

## 四、高并发性能测试与一致性修复

### 问题复现

150 并发抽卡，复现 MySQL「读-改-写」竞态，pity 状态丢失 38 次更新。

### 修复路径（每一层都是真实踩过的坑）

1. 加 `SELECT ... FOR UPDATE` 行锁 → 正确性修复
2. 发现 `FOR UPDATE` 锁不住「不存在的行」→ 首行并发 INSERT 死锁
3. 尝试 `ON DUPLICATE KEY UPDATE` → 原子但并发插入同一行仍因间隙锁死锁
4. 最终方案：**状态行前置到注册时初始化，抽卡接口只锁已存在的行**

### 验证结果

| 场景 | 结果 |
|---|---|
| 修复前（单用户150并发） | pity5=112，丢失 38 次 |
| 修复后（单用户150并发） | pity5=成功数，零丢失 |
| 修复后（30用户×5次） | 150/150 成功，零失败零死锁 |

---

## 运行

```powershell
# 1. UDP 服务端（端口 9000）
cd apps/backend/src && python server.py

# 2. UDP 故障注入代理（客户端连 9001，转发 9000）
cd apps/backend/src && python -m rludp.proxy

# 3. HTTP 平台后端（端口 8001）
cd apps/backend/src && python -m uvicorn src.app.backend.main:app --port 8001 --reload

# 4. 前端（apps/web）
cd apps/web && pnpm install && pnpm dev
```

## 测试

```powershell
cd apps/backend
python -m pytest src/tests/ -v
```

## 高并发压测

```powershell
cd apps/backend/src
python app/backend/script/load_test.py
```

---

## 发现并修复的边界缺陷

| # | 缺陷 | 根因 | 修复 |
|---|---|---|---|
| 1 | 连接生命周期缺失 | 用源地址标识连接，且无销毁机制 | FIN + 空闲超时 |
| 2 | 弱网下抽卡重复执行 | 业务层缺失幂等键 | request_id 幂等缓存 |
| 3 | 高并发 pity 丢失更新 | 读-改-写无锁 | SELECT FOR UPDATE 行锁 |
| 4 | 首行并发插入死锁 | FOR UPDATE 锁不住不存在的行 | 状态行前置到注册时初始化 |

详见 `docs/` 目录下的缺陷记录与并发知识文档。
