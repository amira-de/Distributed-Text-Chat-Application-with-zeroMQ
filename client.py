import sys
import zmq
import threading

def envoyer(client, message):
    client.send_multipart([b"", (message + "\n").encode()])

def recevoir(client):
    #le client reçoit un message en plusieurs parties (frames)
    frames = client.recv_multipart()
    message = frames[-1].decode().strip()
    print(message)

def connecter(server_ip, port):
    context = zmq.Context()
    client = context.socket(zmq.DEALER)
    client.connect("tcp://" + server_ip + ":" + port)
    return client

def lire_clavier(client):
    while True:
        ligne = input()
        envoyer(client, ligne)
        if ligne == "quit":
            print("Goodbye ! Disconnecting...")
            break

def main():
    username  = sys.argv[1]
    server_ip = sys.argv[2]
    port      = sys.argv[3]

    client = connecter(server_ip, port)
    print("  Connected to " + server_ip + ":" + port)
    print("  Logged in as : " + username)
    print("  Type 'quit' to exit")
    print("")

    envoyer(client, username)

    poller = zmq.Poller()
    poller.register(client, zmq.POLLIN)

    t = threading.Thread(target=lire_clavier, args=(client,), daemon=True)
    t.start()

    while t.is_alive():
        events = dict(poller.poll(timeout=100))
        if client in events:
            recevoir(client)

    client.close()

main()