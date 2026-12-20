# GameQA —— 游戏弱网与测试技术栈

一个以「游戏抽卡」为业务载体的质量保障项目，核心价值在于：**从零实现可靠 UDP 传输层，并构建可配置故障注入的弱网专项测试工具，验证抽卡服务的幂等性与状态一致性。**

## 项目组成

| 模块 | 说明 |
|---|---|
| `rludp/` | 可靠 UDP 协议栈：分包/累积ACK/超时重传/RTT估计/去重/重排 |
| `app/` | 抽卡业务：纯函数状态机（软/硬保底、大保底、定轨）+ request_id 幂等 |
| `tests/` | 冒烟测试 + 幂等测试 + 弱网场景矩阵测试 |

## 核心亮点

### 1. 可靠 UDP 传输层（自研）
- 自定义 8 字节包头（magic/version/type/seq），单包 ≤1300B 规避 MTU
- 累积 ACK、超时重传 + 指数退避、SRTT/RTTVAR/RTO（RFC 6298 风格）、Karn 算法
- 接收端去重 + 乱序缓冲，保证「恰好一次、按序、完整」送达
- 确定性故障注入（SimLink）：丢包/延迟/乱序/重复/损坏，seed 可复现

### 2. 弱网专项测试工具
- 真实 UDP 故障注入代理（proxy.py）：站在 client/server 中间，注入丢包/延迟/抖动/重复
- 观测计数器：dropped/delayed/duplicated，量化故障影响
- 弱网场景矩阵测试：遍历多种故障组合，验证传输不变量

### 3. 抽卡业务幂等
- 弱网下「业务层重试」会导致抽卡请求被重复执行、pity 状态被重复推进
- 通过 request_id 幂等键实现「同一请求只执行一次」，重试返回缓存结果
- 核心洞察：**传输层可靠 ≠ 业务层幂等**

## 运行

```powershell
# 起服务端（端口 9000）
cd apps/backend/src && python server.py

# 起故障注入代理（客户端连 9001，转发到 9000）
cd apps/backend/src && python -m rludp.proxy

# 起客户端（连代理 9001）
cd apps/backend/src && python client.py