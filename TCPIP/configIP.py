# configIP.py
from ipaddress import ip_address

SERVER_IP = "192.168.0.1"   
SERVER_PORT = 4000      

def update_config(IP=None, PORT=None):
    global SERVER_IP, SERVER_PORT
    if IP is not None:
        ip_address(str(IP))  
        SERVER_IP = str(IP)
    if PORT is not None:
        port = int(PORT)
        if not (1 <= port <= 65535):
            raise ValueError("PORT out of range")
        SERVER_PORT = port
