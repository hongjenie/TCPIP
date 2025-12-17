# tcp_socket_client.py
import socket
from ipaddress import ip_address
#from configIP import SERVER_IP, SERVER_PORT, update_config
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

    def connect(self, *, auto_discover: bool = False,
                subnet_base: str | None = None,
                scan_timeout: float = 0.3,
                logger=None) -> bool:

        if self.IP == "0.0.0.0":
            raise ValueError("0.0.0.0으로 접속불가")

        # 1) 먼저 지정 IP/PORT로 connect
        if self.connect_once(logger=logger):
            return True

        # 2) 실패했고 auto_discover=True면 스캔 후 재시도
        if not auto_discover:
            return False

        if not subnet_base:
            # subnet_base 없으면 스캔 불가 (예: "192.168.0")
            if logger:
                logger("[CLIENT] subnet_base가 없어 스캔을 수행할 수 없습니다.")
            return False

        if logger:
            logger(f"[CLIENT] 연결 실패 → 스캔 시작: {subnet_base}.1~254:{self.PORT}")

        devices = scan_for_controllers(subnet_base=subnet_base, port=self.PORT,
                                       timeout=scan_timeout, logger=logger)

        if not devices:
            if logger:
                logger("[CLIENT] 스캔 결과: 대상 없음")
            return False

        # 3) 첫 번째 후보로 IP/PORT 갱신 후 재연결 (필요시 사용자 선택 로직으로 변경)
        self.IP, self.PORT = devices[0]
        if logger:
            logger(f"[CLIENT] 스캔 결과로 재시도: {self.IP}:{self.PORT}")

        return self.connect_once(logger=logger)

    def connect_once(self, logger=None) -> bool:
        try:
            ip_address(self.IP)
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.settimeout(3.0)
            if logger:
                logger(f"[CLIENT] 접속 시도: {self.IP}:{self.PORT}")
            else:
                print(f"[CLIENT] 접속 시도: {self.IP}:{self.PORT}")

            self.sock.connect((self.IP, self.PORT))

            if logger:
                logger("[CLIENT] 서버 접속 성공")
            else:
                print("[CLIENT] 서버 접속 성공")
            return True

        except Exception as e:
            if logger:
                logger(f"[CLIENT][에러] 접속 실패: {e}")
            else:
                print(f"[CLIENT][에러] 접속 실패: {e}")
            self.close()
            return False

    def connect_with_discovery(self, subnet_base: str, timeout: float = 0.3, logger=None) -> bool:
        if self.connect():
            return True

        devices = scan_for_controllers(subnet_base=subnet_base, port=self.PORT,
                                       timeout=timeout, logger=logger)
        if not devices:
            return False

        self.IP, self.PORT = devices[0]
        return self.connect()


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
            return data.decode(errors="replace") # decode: Turn bytes into string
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
        #print("=== TCP SOCKET CLIENT ===")

        #ip_in = input(f"서버 IP 입력: ").strip()
        #port_in = input(f"서버 포트 입력 (기본: ").strip()

        #Enter new settings: IP, PORT
        
        #update_config(IP = ip_in, PORT = port_in)

        client = TCPClient(scan_for_controllers.target_ip, scan_for_controllers.port)

        #if client.connect():
        #    while True:
        #        msg = input("메시지 입력('quit' 종료): ")
        #        if not msg:
        #            continue
        #        if msg.lower() == "quit":
        #            break
        #        try:
        #            payload = msg.strip() +"\r\n"
        #            #client.sock.sendall(payload.encode())
        #            print(f"[CLIENT] 송신 완료: ({len(payload)} bytes) : {repr(payload)}")
        #            
        #            client.sock.settimeout(3.0)
        #            try:
        #                data = client.sock.recv(4096)
        #            except socket.timeout:
        #                print("[CLIENT] 수신 대기 시간 초과")
        #                continue    
        #            if not data:
        #                    print("[CLIENT] 서버가 연결을 닫았습니다.")
        #                    break
        #            decode = data.decode(errors="replace")
        #            print(f"CLIENT] 수신 성공 ({len(data)} bytes)")    
        #            print(f"[CLIENT] 수신 데이터: {repr(decode)}")
        #        except Exception as e:
        #            print(f"[CLIENT][에러] 통신 중 오류 발생: {e}")
        #            break
        #            
        #        resp = client.send_and_recv(msg.strip() + "\r\n")
        #        if resp is not None:
        #            print("[CLIENT] 서버 응답:", resp)
        if client.connect():
            while True:
                msg = input("메시지 입력('quit' 종료): ").strip()
                if not msg:
                    continue
                if msg.lower() == "quit":
                    break
                
                payload = msg + "\r\n"
                resp = client.send_and_recv(payload)
                if resp is None:
                    print("[CLIENT] 응답 없음/연결 종료/오류")
                    break
                print(f"[CLIENT] 서버 응답: {resp!r}")            
    
    except Exception as e:
        print(f"[CLIENT ERROR] {e}")
    finally:
        try:
            client.close()
        except Exception:
            pass
