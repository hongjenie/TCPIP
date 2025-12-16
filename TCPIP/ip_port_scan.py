import socket
#from ui import ClientController    
from configIP import SERVER_IP, SERVER_PORT
from typing import Callable, Optional

 #network base address
subnet_base: str = "192.168.0"

#find host
def scan_for_controllers(subnet_base: str, port: int, timeout: float = 0.3,
                         logger: Optional[Callable[[str], None]] = None):
    found = []
    log = logger or (lambda _: None)

    for host in range(1, 255):
        target_ip = f"{subnet_base}.{host}"
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(timeout)
                if target_ip == SERVER_IP and port == SERVER_PORT:
                    s.connect((target_ip, port))
                    log(f"[SCAN] Found: {target_ip}:{port}")
                    found.append((target_ip, port))
        except (socket.timeout, ConnectionRefusedError, OSError):
            continue
    return found
