# qt_client_ui.py
import sys, socket, threading
from PyQt5 import QtWidgets, QtCore
from tcp_socket_client import TCPClient
from ip_port_scan import scan_for_controllers

class ClientController(QtCore.QObject):
    log = QtCore.pyqtSignal(str)
    connected = QtCore.pyqtSignal(bool)
    received = QtCore.pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.client: TCPClient | None = None
        self._rx_th: threading.Thread | None = None
        self._rx_stop = threading.Event()

    def connect_to(self, ip: str, port: int):
        self.client = TCPClient(ip, port)
        ok = self.client.connect()
        self.connected.emit(ok)
        if not ok:
            self.log.emit("[ERR] Connected Failed")
            return
        self.log.emit(f"[OK] Connected Done. IP: {ip}, PORT: {port}")

        # 수신 스레드 시작 (blocking recv를 분리)
        self._rx_stop.clear()
        self._rx_th = threading.Thread(target=self._rx_loop, daemon=True)
        self._rx_th.start()

    def _rx_loop(self):
        try:
            sock = self.client.sock
            if not sock:
                return
            sock.settimeout(0.2)  # 폴링 간격
            buf = bytearray()
            while not self._rx_stop.is_set():
                try:
                    chunk = sock.recv(4096)
                    if not chunk:
                        self.log.emit("[INFO] Server disconnected")
                        self.connected.emit(False)
                        break
                    buf += chunk
                    # 라인 단위로 끊어서 내보내기
                    while b"\r\n" in buf:
                        line, _, rest = buf.partition(b"\r\n")
                        buf = bytearray(rest)
                        self.received.emit(line.decode(errors="replace"))
                except socket.timeout:
                    continue
                except Exception as e:
                    self.log.emit(f"[ERR] Received Error: {e}")
                    break
        finally:
            self.disconnect()
                        
    def disconnect(self):
        self._rx_stop.set()
        if self.client:
            self.client.close()
            self.client = None
        self.connected.emit(False)
        self.log.emit("[INFO] connected closed")        
        
    @QtCore.pyqtSlot(str)
    def send_line(self, text: str):
        if not self.client or not self.client.sock:
            self.log.emit("[WARN] Not connected yet")
            return
        payload = (text.strip() + "\r\n").encode()
        
        clean = text.strip()
        payload = (clean + "\r\n").encode("utf-8")
        
        try:
            self.client.sock.sendall(payload)
            self.log.emit(f"[TX] {clean}")
        except Exception as e:
            self.log.emit(f"[ERR] Send Error: {e}")
                    
class ScanWorker(QtCore.QObject):
    finished = QtCore.pyqtSignal(list)   # [(ip, port), ...]
    log = QtCore.pyqtSignal(str)

    def __init__(self, subnet_base: str, port: int, timeout: float = 0.2):
        super().__init__()
        self.subnet_base = subnet_base
        self.port = port
        self.timeout = timeout         
            
    @QtCore.pyqtSlot()
    def run(self):
        devices = scan_for_controllers(
            subnet_base=self.subnet_base,
            port=self.port,
            timeout=self.timeout,
            logger=self.log.emit
        )
        self.finished.emit(devices)

#    @QtCore.pyqtSlot(str)
#    def send_line(self, text: str):
#        if not self.client or not self.client.sock:
#            self.log.emit("[WARN] Not connected yet")
#            return
#        payload = (text.strip() + "\r\n").encode()
#        
#        clean = text.strip()
#        payload = (clean + "\r\n").encode("utf-8")
#        
#        try:
#            self.client.sock.sendall(payload)
#            self.log.emit(f"[TX] {clean}")
#        except Exception as e:
#            self.log.emit(f"[ERR] Send Error: {e}")

class MainWin(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("TCP/IP Communication")
        self.ip = QtWidgets.QLineEdit("")
        self.port = QtWidgets.QLineEdit("")
        self.btn_conn = QtWidgets.QPushButton("Connect")
        self.btn_disc = QtWidgets.QPushButton("Disconnect")
        self.btn_scan = QtWidgets.QPushButton("Scan")
        self.msg = QtWidgets.QLineEdit()
        self.btn_send = QtWidgets.QPushButton("Send")
        self.log = QtWidgets.QPlainTextEdit()
        self.log.setReadOnly(True)

        form = QtWidgets.QFormLayout()
        form.addRow("IP", self.ip)
        form.addRow("Port", self.port)

        top = QtWidgets.QHBoxLayout()
        top.addWidget(self.btn_conn)
        top.addWidget(self.btn_disc)
        top.addWidget(self.btn_scan)
        
        bottom = QtWidgets.QHBoxLayout()
        bottom.addWidget(self.msg)
        bottom.addWidget(self.btn_send)

        lay = QtWidgets.QVBoxLayout(self)
        lay.addLayout(form)
        lay.addLayout(top)
        lay.addWidget(self.log)
        lay.addLayout(bottom)

        self.Ctrl = ClientController()
        self.Ctrl.log.connect(self._append)
        self.Ctrl.connected.connect(self._on_connected)
        self.Ctrl.received.connect(lambda s: self._append(f"[RX] {s}"))

        self.btn_conn.clicked.connect(self._do_connect)
        self.btn_disc.clicked.connect(self.Ctrl.disconnect)
        self.btn_scan.clicked.connect(self._do_scan)
        self.btn_send.clicked.connect(lambda: self.Ctrl.send_line(self.msg.text()))
        self.msg.returnPressed.connect(self.btn_send.click)

    def _local_subnet_base(self) -> str:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
        except Exception:
            local_ip = "192.168.0.1"
        finally:
            s.close()
        parts = local_ip.split(".")
        return ".".join(parts[:3]) 

    def _do_scan(self):
        # 포트는 입력칸이 비어있을 수 있으니 기본값 처리
        try:
            port = int(self.port.text().strip())
        except ValueError:
            self._append("[ERR] Port is invalid")
            return

        subnet_base = self._local_subnet_base()
        self._append(f"[INFO] Scan start: {subnet_base}.1~254:{port}")

        self.btn_scan.setEnabled(False)

        # QThread + Worker
        self._scan_thread = QtCore.QThread(self)
        self._scan_worker = ScanWorker(subnet_base=subnet_base, port=port, timeout=0.2)
        self._scan_worker.moveToThread(self._scan_thread)

        self._scan_thread.started.connect(self._scan_worker.run)
        self._scan_worker.log.connect(self._append)
        self._scan_worker.finished.connect(self._scan_finished)

        # 정리
        self._scan_worker.finished.connect(self._scan_thread.quit)
        self._scan_worker.finished.connect(self._scan_worker.deleteLater)
        self._scan_thread.finished.connect(self._scan_thread.deleteLater)

        self._scan_thread.start()

    def _scan_finished(self, devices: list):
        self.btn_scan.setEnabled(True)

        if not devices:
            self._append("[INFO] No devices found")
            return

        ip, port = devices[0]  # 첫 발견을 자동 선택
        self.ip.setText(ip)
        self.port.setText(str(port))
        self._append(f"[OK] Selected: {ip}:{port}")


    def _append(self, text: str):
        self.log.appendPlainText(text)

    def _on_connected(self, ok: bool):
        self.btn_conn.setEnabled(not ok)
        self.btn_disc.setEnabled(ok)
        self.btn_send.setEnabled(ok)
        self.msg.setEnabled(ok)

    def _do_connect(self):
        ip = self.ip.text().strip()
        port = int(self.port.text().strip())
        self.Ctrl.connect_to(ip, port)

def main():
    app = QtWidgets.QApplication(sys.argv)
    w = MainWin()
    w.resize(850, 550)
    w.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
