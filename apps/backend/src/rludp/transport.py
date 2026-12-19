"""UDP 传输适配器：把 asyncio DatagramTransport 适配成 Connection 的 Channel。"""
import time


class UdpChannel:
    """单对端通道：把 Connection 的 send/attach/now 接口翻译成 socket 操作。

    Connection 调 send(data, src, dst) 时，本类忽略 src/dst，
    用构造时固定的 peer_addr 发送（因为真实 socket 是"连到谁就发给谁"）。
    """

    def __init__(self, transport, peer_addr):
        self.transport = transport
        self.peer_addr = peer_addr      # (ip, port)
        self._on_data = None

    def send(self, data, src=None, dst=None):
        self.transport.sendto(data, self.peer_addr)

    def now(self):
        return time.monotonic() * 1000.0

    def attach(self, name, cb):
        self._on_data = cb

    def deliver(self, data):
        """由 DatagramProtocol 收到真实网络包时调用，交给 Connection。"""
        if self._on_data is not None:
            self._on_data(data)