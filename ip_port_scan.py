import socket
#from ui import ClientController    
from typing import Callable, Optional, List, Tuple
 #network base address
subnet_base: str = "192.168.0"

def scan_for_controllers(
    subnet_base: str,
    port: int,
    timeout: float = 0.2,
    logger: Optional[Callable[[str], None]] = None
) -> List[Tuple[str, int]]:
    found = []
    log = logger or (lambda _: None)

    for host in range(1, 255):
        target_ip = f"{subnet_base}.{host}"
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(timeout)
                s.connect((target_ip, port)) 
            log(f"[SCAN] Found: {target_ip}:{port}")
            found.append((target_ip, port))
        except (socket.timeout, ConnectionRefusedError, OSError):
            continue

    return found


##find host
#def find_first_controller(subnet_base: str, timeout: float = 0.2, logger=None):
#    log = logger or (lambda _: None)
#
#    for host in range(1, 255):
#        target_ip = f"{subnet_base}.{host}"
#        for port in (10000,):  
#            try:
#                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
#                    s.settimeout(timeout)
#                    s.connect((target_ip, port))   
#                log(f"[SCAN] Found: {target_ip}:{port}")
#                return target_ip, port      
#            except (socket.timeout, ConnectionRefusedError, OSError):
#                continue
#
#    return None

#                if target_ip == configIP.SERVER_IP and port == configIP.SERVER_PORT:
#                    s.connect((configIP.SERVER_IP, configIP.SERVER_PORT))
#                    log(f"[SCAN] Found: {target_ip}:{port}")
#                    found.append((target_ip, port))
#        except (socket.timeout, ConnectionRefusedError, OSError):
#            continue
#    return found
