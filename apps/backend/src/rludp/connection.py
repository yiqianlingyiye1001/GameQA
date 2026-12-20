"""会话整合：把 sender + receiver + rtt 绑成一个连接（M0.4）。"""
from .config import DEFAULT_RUDP_CONFIG
from .packet import Packet, TYPE_DATA, TYPE_FIN, make_fin
from .sender import Sender
from .receiver import Receiver
from .rtt import RttEstimator


class Connection:
    """一条可靠 UDP 连接（客户端/服务端各自的收发会话）。

    依赖一个 Channel 抽象（send/now/attach），因此：
    - 测试时底层是 SimLink（虚拟、确定性、快）
    - 生产时底层是 asyncio socket（真实）

    对外接口：
    - send(data: bytes)：可靠发送（保证最终送达）
    - recv() -> bytes：按序、恰好一次地收
    - close()：关闭
    """

    def __init__(self, channel, name, peer, config=None, on_message=None):
        self.channel = channel
        self.config = config or DEFAULT_RUDP_CONFIG
        self.name = name
        self.peer = peer
        self.on_message = on_message  # 新增：收到完整业务消息时的回调

        self.on_close = None
        self.last_active = channel.now()



        channel.attach(self.name, self._on_data)

        self.sender = Sender(channel, name, peer, config=self.config)
        self.receiver = Receiver(channel, name, peer,
                                 on_deliver=self._on_deliver)
        self.rtt = self.sender.rtt
        # 数据包队列？
        self._incoming = []
        self.closed = False

    def _on_data(self, data: bytes):
        self.last_active = self.channel.now()  # 每次收到包都刷新
        pkt = Packet.decode(data)
        if pkt.type == TYPE_DATA:
            self.receiver.receive(data) # DATA → 接收端（去重/重排/投递）
        elif pkt.type == TYPE_FIN:  # ← 新增：处理 FIN
            if self.on_close is not None:
                self.on_close(self)
        else:
            self.sender.receive(pkt)  # ACK 等， # ACK → 发送端（释放缓冲/采 RTT）


    def send(self, data: bytes):
        """可靠发送：把字节交给 sender（入缓冲 + 发包），并立即驱动一次。"""
        if self.closed:
            raise ConnectionError("closed")
        self.sender.send(data)
        self._pump()

    def recv(self) -> bytes:
        """按序、恰好一次地取一条已投递的消息。没有则返回 None。"""
        if self._incoming:
            return self._incoming.pop(0)
        return None

    def _pump(self):
        """推进底层时钟 + 触发发送端超时检查。"""
        if hasattr(self.channel, "advance"):
            self.channel.advance(0)     # SimLink：推进 0ms，投递所有到期包
        self.sender.tick()

    def _on_deliver(self, payload):
        if self.on_message is not None:
            self.on_message(payload)  # 服务端：直接交给业务处理
        else:
            self._incoming.append(payload)  # 客户端：排队等 recv

    def close(self):
        """主动关闭：发一个 FIN 给对端。"""
        if self.closed:
            return
        self.closed = True
        # 注意：FIN 是控制包，直接发，不走 sender 的可靠缓冲
        self.channel.send(make_fin().encode(), self.name, self.peer)