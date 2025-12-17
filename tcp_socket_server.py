# tcp_socket_server.py
import socket
from ipaddress import ip_address
#from configIP import SERVER_IP, SERVER_PORT, update_config
from ip_port_scan import scan_for_controllers

class TCPConnection:
    def __init__(self, IP, PORT):
        self.server_socket = None
        self.conn = None
        self.IP = str(IP)
        self.PORT = int(PORT)
        self.openflag = False

    def start_server(self):
        """서버 소켓 생성 및 바인드"""
        try:
            ip_address(self.IP)
                
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

            print(f"[SERVER] 바인드 시도: {self.IP}:{self.PORT}")
            self.server_socket.bind((self.IP, self.PORT))
            self.server_socket.listen(5)
            print(f"[SERVER] 리스닝 중: {self.IP}:{self.PORT}")
            print(f"TESTBINDING")

        except OSError as e:
            if getattr(e, "winerror", None) == 10049 or \
               "cannot assign requested address" in str(e).lower():
                print(f"[SERVER] 바인드 실패: {self.IP} 주소를 사용할 수 없습니다.")
                print("[SERVER] 0.0.0.0 (모든 인터페이스)로 폴백 시도 중...")
                try:
                    self.server_socket.bind(("0.0.0.0", self.PORT))
                    self.server_socket.listen(5)
                    self.IP = "0.0.0.0"
                    print(f"[SERVER] 리스닝 중(폴백): {self.IP}:{self.PORT}")
                except Exception as e2:
                    print(f"[SERVER] 폴백도 실패했습니다: {e2}")
                    self.close()
                    raise
            else:
                print(f"[SERVER] 소켓 에러: {e}")
                self.close()
                raise

    def accept_connection(self):
        if not self.server_socket:
            print("[SERVER] 서버 소켓이 초기화되지 않았습니다.")
            return False

        print("[SERVER] 클라이언트 연결 대기 중...")
        self.conn, addr = self.server_socket.accept()
        print(f"[SERVER] 클라이언트 접속: {addr}")
        return True

    def send_receive(self, cmd):
        """수신/송신용"""
        if not cmd or len(cmd.strip()) == 0:
            raise ValueError("Command cannot be empty.")

        if self.conn:
            self.conn.sendall(cmd.encode())
            data = self.conn.recv(1024)
            return data.decode() if data else None
        return None

    def close(self):
        """소켓 정리"""
        if self.conn:
            try:
                self.conn.close()
            except Exception:
                pass
            self.conn = None

        if self.server_socket:
            try:
                self.server_socket.close()
            except Exception:
                pass
            self.server_socket = None


class TCPSocketServer(TCPConnection):
    def __init__(self, IP, PORT):
        super().__init__(IP, PORT)

    def run_server(self):
        try:
            self.start_server()
            if self.accept_connection():
                self.openflag = True
                while True:
                    data = self.conn.recv(4096)
                    CMD = input("Command to send (quit 입력 시 종료): ")                    
                    if CMD.lower() == 'quit':
                        break
                    response = self.send_receive(CMD)
                    if response:
                        print(f"[SERVER] 수신: {response}")
        
                    reply = f"서버가 '{CMD}' 수신 완료\r\n"
                    self.conn.sendall(reply.encode())
        finally:
            self.close()
            self.openflag = False


def detect_local_ip():
    """현재 PC의 실제 로컬 IP를 감지 (실제 송신 없음)"""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"
    finally:
        s.close()

if __name__ == "__main__":
    try:
        print("=== TCP SOCKET SERVER ===")
        local_ip = detect_local_ip()
        #ip_input = input(f"서버 바인드 IP 입력 (기본={local_ip}): ").strip() or local_ip
        #port_input = input(f"서버 포트 입력 (기본={SERVER_PORT}): ").strip() or SERVER_PORT

        #update_config(IP=ip_input, PORT=port_input)#

        server = TCPSocketServer(scan_for_controllers.starget_ip, scan_for_controllers.SERVER_PORT)
        server.run_server()

    except Exception as e:
        print(f"[SERVER ERROR] {e}")
