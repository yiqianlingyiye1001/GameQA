"""对外高层 API：可靠 UDP 服务端与客户端（接入真实 asyncio）。"""
import asyncio

from .config import DEFAULT_RUDP_CONFIG
from .connection import Connection
from .transport import UdpChannel

TICK_INTERVAL = 0.02     # 20ms：重传检查周期（远小于 RTO）


# ============ 服务端 ============
class ReliableUdpServer:
    """一对多：一个 socket 服务多个客户端，按 addr 维护 Connection。"""

    def __init__(self, config=None):
        self.config = config or DEFAULT_RUDP_CONFIG
        self._transport = None
        self._handler = None
        # addr -> Connection，所有客户端连接，可以个根据这个数据反向发送信息
        self._conns = {}
        #
        self._tick_task = None
    # 启用服务端
    async def serve(self, host, port, handler):
        """handler: async (data: bytes) -> bytes"""
        # 保存业务引擎
        self._handler = handler
        # asyncio的核心调度，获取事件循环对象实例
        #
        loop = asyncio.get_running_loop()
        # 创建协议，UDPsocket并监听该socket
        # socket+bind
        # 该socket句柄
        self._transport, _ = await loop.create_datagram_endpoint(
            lambda: self._Proto(self), local_addr=(host, port))
        # 异步实行
        # 创建协程
        self._tick_task = asyncio.ensure_future(self._tick_loop())
        print(f"[rludp server] listening on {host}:{port}")
        # 阻塞主线程，等待退出
        await asyncio.Event().wait()      # 一直运行
    # 协议实例
    class _Proto(asyncio.DatagramProtocol):
        def __init__(self, server):
            self.server = server

        def datagram_received(self, data, addr):
            self.server._on_datagram(data, addr)

    def _on_datagram(self, data, addr):
        """收到一个真实网络包：找到（或新建）该客户端的 Connection 并投喂。"""
        conn = self._conns.get(addr)
        if conn is None:
            channel = UdpChannel(self._transport, addr)
            conn = Connection(channel, "server", "client",
                              config=self.config,
                              on_message=lambda p: self._dispatch(conn, p))
            self._conns[addr] = conn
        conn.channel.deliver(data)

    def _dispatch(self, conn, payload):
        """业务消息到达，启动异步处理。"""
        asyncio.ensure_future(self._handle(conn, payload))

    async def _handle(self, conn, payload):
        try:
            reply = await self._handler(payload)      # 调 gacha.handle
        except Exception as exc:
            reply = f'{{"ok": false, "error": "{exc}"}}'.encode("utf-8")
        conn.send(reply)                              # 可靠回发—

    async def _tick_loop(self):
        try:
            while True:
                for conn in list(self._conns.values()):
                    conn.sender.tick()                 # 每个会话都检查重传
                #     防止网络抖动
                await asyncio.sleep(TICK_INTERVAL)
        except asyncio.CancelledError:
            pass


# ============ 客户端 ============
class ReliableChannel:
    """客户端视角的可靠通道（单对端）。"""

    def __init__(self, config=None):
        self.config = config or DEFAULT_RUDP_CONFIG
        self._transport = None
        self._conn = None
        self._queue = asyncio.Queue()
        self._tick_task = None
        self._closed = False

    async def connect(self, host, port):
        loop = asyncio.get_running_loop()
        self._transport, _ = await loop.create_datagram_endpoint(
            lambda: self._Proto(self),
            local_addr=("0.0.0.0", 0))               # 随机本地端口
        channel = UdpChannel(self._transport, (host, port))
        self._conn = Connection(channel, "client", "server", config=self.config)
        self._tick_task = asyncio.ensure_future(self._tick_loop())

    class _Proto(asyncio.DatagramProtocol):
        def __init__(self, client):
            self.client = client

        def datagram_received(self, data, addr):
            self.client._on_datagram(data)

    def _on_datagram(self, data):
        if self._conn is not None:
            self._conn.channel.deliver(data)

    async def send(self, data: bytes) -> None:
        self._conn.send(data)                         # 可靠发送

    async def recv(self) -> bytes:
        return await self._queue.get()                # 阻塞等待

    async def _tick_loop(self):
        try:
            while True:
                self._conn.sender.tick()              # 检查重传
                while True:                            # 把已投递消息搬到 queue
                    m = self._conn.recv()
                    if m is None:
                        break
                    self._queue.put_nowait(m)
                await asyncio.sleep(TICK_INTERVAL)
        except asyncio.CancelledError:
            pass

    def close(self) -> None:
        self._closed = True
        if self._tick_task:
            self._tick_task.cancel()
        if self._transport:
            self._transport.close()