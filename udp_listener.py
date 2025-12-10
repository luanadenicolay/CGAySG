import socket
from pythonosc import dispatcher
from pythonosc import osc_server
import threading

IP_ENTRADA = "0.0.0.0"
PORT_ENTRADA = 9000

UNITY_IP = "192.168.100.20"
UNITY_PORT = 5055

udp_sender = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

smooth_intensity = 0.0
prev_x = None


def handle_accel(address, *args):
    global smooth_intensity, prev_x

    if len(args) < 3:
        return

    x, y, z = args[0], args[1], args[2]

    if prev_x is None:
        prev_x = x
        return

    delta_x = abs(x - prev_x)
    prev_x = x

    if delta_x < 0.01:
        delta_x = 0.0

    delta_x = min(delta_x, 0.20)
    intensity = delta_x / 0.20

    smooth_intensity = smooth_intensity * 0.80 + intensity * 0.20

    msg = f"{smooth_intensity:.2f}"
    udp_sender.sendto(msg.encode(), (UNITY_IP, UNITY_PORT))
    print("📤 Intensidad enviada:", msg)



#  ROTACIÓN 

def handle_attitude(address, *args):
    if len(args) < 4:
        return

    qx, qy, qz, qw = args[0], args[1], args[2], args[3]

    msg = f"ROT {qx:.4f} {qy:.4f} {qz:.4f} {qw:.4f}"
    udp_sender.sendto(msg.encode(), (UNITY_IP, UNITY_PORT))
    print("📤 Rotación enviada:", msg)



#  SERVIDOR OSC

dispatcher = dispatcher.Dispatcher()
dispatcher.map("/comote/v3/0/accelerometer", handle_accel)
dispatcher.map("/comote/v3/0/attitude", handle_attitude)

server = osc_server.ThreadingOSCUDPServer((IP_ENTRADA, PORT_ENTRADA), dispatcher)

print(f"\n📡 Escuchando acelerómetro y attitude en puerto {PORT_ENTRADA}")
print(f"🚀 Enviando datos → {UNITY_IP}:{UNITY_PORT}\n")

thread = threading.Thread(target=server.serve_forever)
thread.start()
