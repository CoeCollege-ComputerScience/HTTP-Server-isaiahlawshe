import socket
import threading
import os
from netTools import getMessage, getIPAddress

WEB_ROOT = "public_html"


class Server:

    def __init__(self):
        self.functionMap = {}

    def endpoint(self, path):
        def register(func):
            self.functionMap[path] = func
            return func
        return register

    def processRequest(self, s, addr):
        request = getMessage(s)
        print(request)

        resource = request.split()[1]

        if resource in self.functionMap:
            response = self.functionMap[resource]()
            response = response.encode()
            header = "HTTP/1.0 200 OK\r\n"
            header += "Content-Type: text/html\r\n"
            header += f"Content-Length: {len(response)}\r\n\r\n"
            s.send(header.encode() + response)

        else:
            file_path = os.path.join(WEB_ROOT, resource.lstrip("/"))

            if os.path.isfile(file_path):
                with open(file_path, "rb") as f:
                    data = f.read()

                header = "HTTP/1.0 200 OK\r\n"
                header += "Content-Length: " + str(len(data)) + "\r\n\r\n"
                s.send(header.encode() + data)
            else:
                s.send(b"HTTP/1.0 404 Not Found\r\n\r\nNot Found")

        s.close()

    def handleClient(self, s, addr):
        self.processRequest(s, addr)

    def run(self):
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((getIPAddress(), 8080))
        server.listen(5)

        print("Server running on port 8080")

        while True:
            s, addr = server.accept()
            threading.Thread(
                target=self.handleClient,
                args=(s, addr)
            ).start()