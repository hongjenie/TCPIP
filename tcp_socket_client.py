# tcp_socket_client.py
import socket
from ipaddress import ip_address
from configIP import SERVER_IP, SERVER_PORT, update_config
from ip_port_scan import scan_for_controllers 

class TCPClient:
    def __init__(self, IP, PORT):
        self.IP = str(IP)
        self.PORT = int(PORT)
        self.sock: socket.socket | None = None

#    def connect(self) -> bool:        
#        if self.IP == "0.0.0.0":
#            raise ValueError("0.0.0.0으로 접속불가")
#        try:
#            ip_address(self.IP)
#            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
#            print(f"[CLIENT] 접속 시도: {self.IP}:{self.PORT}")
#            self.sock.connect((self.IP, self.PORT))
#            print("[CLIENT] 서버 접속 성공")
#            return True
#        except Exception as e:
#            print(f"[CLIENT][에러] 접속 실패: {e}")
#            self.close()
#            return False

    def connect(self) -> bool:        
        if self.IP == "0.0.0.0":
            raise ValueError("0.0.0.0으로 접속불가")
        try:
            ip_address(self.IP)
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            print(f"[CLIENT] 접속 시도: {self.IP}:{self.PORT}")
            self.sock.connect((self.IP, self.PORT))
            print("[CLIENT] 서버 접속 성공")
            return True
        except Exception as e:
            print(f"[CLIENT][에러] 접속 실패: {e}")
            self.close()
            return False

    def send_and_recv(self, message: str) -> str | None:
        if not self.sock:
            print("[CLIENT][경고] 아직 서버와 연결되지 않았습니다.")
            return None
        try:
            if not message or not message.strip():
                print("[CLIENT] 빈 메시지는 전송하지 않음")
                return None
            self.sock.sendall(message.encode())
            data = self.sock.recv(1024)
            if not data:
                print("[CLIENT] 서버가 연결을 닫았습니다.")
                return None
            return data.decode(errors="replace")
        except Exception as e:
            print(f"[CLIENT][에러] 통신 실패: {e}")
            return None

    def close(self):
        if self.sock:
            try:
                self.sock.close()
            except Exception:
                pass
            self.sock = None


if __name__ == "__main__":
    try:
        print("=== TCP SOCKET CLIENT ===")

        ip_in = input(f"서버 IP 입력 (기본={SERVER_IP}): ").strip()
        port_in = input(f"서버 포트 입력 (기본={SERVER_PORT}): ").strip()

        #Enter new settings: IP, PORT
        
        update_config(IP = ip_in, PORT = port_in)

        client = TCPClient(SERVER_IP, SERVER_PORT)

        if client.connect():
            while True:
                msg = input("메시지 입력('quit' 종료): ")
                if not msg:
                    continue
                if msg.lower() == "quit":
                    break
                try:
                    payload = msg.strip() +"\r\n"
                    client.sock.sendall(payload.encode())
                    print(f"[CLIENT] 송신 완료: ({len(payload)} bytes) : {repr(payload)}")
                    
                    client.sock.settimeout(3.0)
                    try:
                        data = client.sock.recv(4096)
                    except socket.timeout:
                        print("[CLIENT] 수신 대기 시간 초과")
                        continue    
                    if not data:
                            print("[CLIENT] 서버가 연결을 닫았습니다.")
                            break
                    decode = data.decode(errors="replace")
                    print(f"CLIENT] 수신 성공 ({len(data)} bytes)")    
                    print(f"[CLIENT] 수신 데이터: {repr(decode)}")
                except Exception as e:
                    print(f"[CLIENT][에러] 통신 중 오류 발생: {e}")
                    break
                    
                resp = client.send_and_recv(msg.strip() + "\r\n")
                if resp is not None:
                    print("[CLIENT] 서버 응답:", resp)
    except Exception as e:
        print(f"[CLIENT ERROR] {e}")
    finally:
        try:
            client.close()
        except Exception:
            pass
