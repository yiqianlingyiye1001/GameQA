"""UDP 故障注入代理：丢包 + 延迟/抖动 + 重复 + 乱序，seed 可复现。"""
import asyncio
import random


class FaultyProxy:
    def __init__(self, client_port=9001, server_addr=("127.0.0.1", 9000),
                 drop_rate=0.0, delay_ms=0, jitter_ms=0,
                 dup_rate=0.0, seed=None):
        self.client_port = client_port
        self.server_addr = server_addr
        self.drop_rate = drop_rate
        self.delay_ms = delay_ms
        self.jitter_ms = jitter_ms
        self.dup_rate = dup_rate
        self.rng = random.Random(seed)

        # 观测计数器
        self.dropped = 0
        self.delayed = 0
        self.duplicated = 0     # ← 新增
        self.forwarded = 0

        self._client_transport = None
        self._server_transport = None
        self._client_addrs = set()
        self._loop = None

    # ---------- 故障决策 ----------
    def _should_drop(self):
        if self.rng.random() < self.drop_rate:
            self.dropped += 1
            return True
        return False

    def _schedule_delay(self):
        jitter = self.rng.uniform(0, self.jitter_ms) if self.jitter_ms > 0 else 0.0
        return self.delay_ms + jitter

    def _do_send(self, transport, data, addr):
        """真正发送：含重复包。乱序由 jitter（随机延迟）自然产生。"""
        # 重复包：命中则先原样多发一份
        if self.rng.random() < self.dup_rate:
            self.duplicated += 1
            transport.sendto(data, addr)
        # 正常发送（不再攒包，保证 FIN/ACK 等控制包实时发出）
        transport.sendto(data, addr)

    def _forward(self, transport, data, addr, tag):
        if self._should_drop():
            print(f"[proxy] DROP {tag} {len(data)}B")
            return
        delay = self._schedule_delay()
        self.forwarded += 1
        if delay <= 0:
            self._do_send(transport, data, addr)
        else:
            self.delayed += 1
            self._loop.call_later(delay / 1000.0, self._do_send, transport, data, addr)

    # ---------- 协议类（不变，调用 _forward） ----------
    class _ClientProto(asyncio.DatagramProtocol):
        def __init__(self, proxy):
            self.proxy = proxy
        def datagram_received(self, data, addr):
            self.proxy._client_addrs.clear()
            self.proxy._client_addrs.add(addr)
            self.proxy._forward(self.proxy._server_transport, data,
                                self.proxy.server_addr, "client->server")

    class _ServerProto(asyncio.DatagramProtocol):
        def __init__(self, proxy):
            self.proxy = proxy
        def datagram_received(self, data, addr):
            for caddr in self.proxy._client_addrs:
                self.proxy._forward(self.proxy._client_transport, data,
                                    caddr, "server->client")

    async def start(self):
        self._loop = asyncio.get_running_loop()
        self._client_transport, _ = await self._loop.create_datagram_endpoint(
            lambda: self._ClientProto(self), local_addr=("127.0.0.1", self.client_port))
        self._server_transport, _ = await self._loop.create_datagram_endpoint(
            lambda: self._ServerProto(self), local_addr=("127.0.0.1", 0))
        print(f"[proxy] client <- :{self.client_port} | server -> {self.server_addr}")
        print(f"[proxy] drop={self.drop_rate} delay={self.delay_ms} jitter={self.jitter_ms} "
              f"dup={self.dup_rate} ")
        try:
            await asyncio.Event().wait()
        finally:
            self.close()

    def close(self):
        # 冲刷残留的 pending 包（避免最后一个包滞留）
        if self._client_transport:
            self._client_transport.close()
        if self._server_transport:
            self._server_transport.close()


async def main():
    # 单独验证重复包：dup_rate=1.0 表示每个包都重复一份
    proxy = FaultyProxy(client_port=9001, server_addr=("127.0.0.1", 9000),
                        dup_rate=0.0, delay_ms=1500, seed=42)
    await proxy.start()


if __name__ == "__main__":
    asyncio.run(main())