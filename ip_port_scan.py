import socket
from ui import ClientController    
from configIP import SERVER_IP, SERVER_PORT

subnet_base: str = "192.168.0"

def scan_for_controllers(subnet_base:str, port:int, controller:ClientController, timeout=0.5):
    found_devices = []

    for host in range(1, 255):
        target_ip = f"{subnet_base}.{host}"
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(timeout)
                if target_ip == SERVER_IP and port == SERVER_PORT:
                    s.connect((SERVER_IP, SERVER_PORT))
                controller.log.emit(f"[CLIENT] Detected Controller IP: {target_ip}:{port}")                
                found_devices.append((target_ip, port))
        except (socket.timeout, ConnectionRefusedError, OSError):
            controller.log.emit(f"[CLIENT] Coudn't find IP and Port. No Controller at: {target_ip}:{port}")
            continue

    return found_devices