import sys
import zmq

def broadcast(server, clients, expediteur, message):
    for cid in clients:
        if cid != expediteur:
            server.send_multipart([cid, b"", message.encode()])

def nouveau_client(server, clients, cid, username):
    clients[cid] = username
    print(username + " a rejoint le chat")
    broadcast(server, clients, cid, username + " joined\n")

def message_normal(server, clients, cid, message):
    username = clients[cid]
    texte = username + ": " + message
    print(texte)
    broadcast(server, clients, cid, texte + "\n")

def client_quitte(server, clients, cid):
    username = clients[cid]
    print(username + " a quitte le chat")
    del clients[cid]
    broadcast(server, clients, cid, username + " left the chat\n")

def main():
    port = sys.argv[1]

    context = zmq.Context()
    server = context.socket(zmq.ROUTER)
    server.bind("tcp://*:" + port)
    print("Serveur demarre sur le port " + port)

    clients = {}

    poller = zmq.Poller()
    poller.register(server, zmq.POLLIN)

    while True:
        events = dict(poller.poll(timeout=100))

        if server in events: 
           # [identity, "", message]
            frames = server.recv_multipart()
            cid     = frames[0]
            message = frames[2].decode().strip()

            if cid not in clients:
                nouveau_client(server, clients, cid, message)
            elif message == "quit":
                client_quitte(server, clients, cid)
            else:
                message_normal(server, clients, cid, message)

main()