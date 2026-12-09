from netTools import *
import threading
import os

WEB_ROOT = "public_html"

def processRequest(s,addr):
    request = getMessage(s)
    print(request)

    if request[:3] == "GET":
        request = request[4:]
        spaceLoc = request.find(' ')
        resource = request[:spaceLoc]
        resource = resource.strip("/")
        file_path = os.path.join(WEB_ROOT, resource)

        if resource[-5:].lower() == ".html":

            if not os.path.isfile(resource):
                response = "HTTP/1.0 404 Not Found\r\n"
                response += "Content-Type: text/plain\r\n"
                response += "\r\n"
                response += "404 - The requested HTML file was not found."
                s.send(response.encode("utf-8"))

            else:
                inFile = open(file_path, "r")
                response = "HTTP/1.0 200 OK\r\n"
                response += "Content-Type: text/html\r\n"
                response += "\r\n"
                response += inFile.read()
                inFile.close()
                s.send(response.encode("utf-8"))



        elif os.path.splitext(resource)[1].lower() in [".jpg", ".jpeg", ".bmp", ".png", ".gif", ".webp"]:

            extension = os.path.splitext(resource)[1].lower()

            mime_types = {

                ".jpg": "image/jpeg",

                ".jpeg": "image/jpeg",

                ".bmp": "image/bmp",

                ".png": "image/png",

                ".gif": "image/gif",

                ".webp": "image/webp"

            }

            if not os.path.isfile(file_path):

                response = "HTTP/1.0 404 Not Found\r\n"

                response += "Content-Type: text/plain\r\n"

                response += "\r\n"

                response += "404 - The requested image was not found."

                s.send(response.encode("utf-8"))


            else:

                inFile = open(file_path, "rb")

                response = "HTTP/1.0 200 OK\r\n"

                response += "Content-Type: " + mime_types[extension] + "\r\n"

                response += "\r\n"

                s.send(response.encode("utf-8"))

                s.sendall(inFile.read())

                inFile.close()

        elif resource.lower() == "favicon.ico":

            if not os.path.isfile(file_path):
                response = "HTTP/1.0 404 Not Found\r\n"
                response += "\r\n"
                response += "Favicon not found."
                s.send(response.encode("utf-8"))

            else:
                inFile = open(file_path, "rb")

                response = "HTTP/1.0 200 OK\r\n"
                response += "Content-Type: image/x-icon\r\n"
                response += "\r\n"

                s.send(response.encode("utf-8"))
                s.sendall(inFile.read())

                inFile.close()

        elif resource.lower().endswith(".pdf"):

            if not os.path.isfile(file_path):
                response = "HTTP/1.0 404 Not Found\r\n"
                response += "Content-Type: text/plain\r\n"
                response += "\r\n"
                response += "404 - PDF file not found."
                s.send(response.encode("utf-8"))

            else:
                inFile = open(file_path, "rb")

                response = "HTTP/1.0 200 OK\r\n"
                response += "Content-Type: application/pdf\r\n"
                response += "\r\n"

                s.send(response.encode("utf-8"))
                s.sendall(inFile.read())

                inFile.close()

        else:

            response = "HTTP/1.0 403 Forbidden\r\n"

            response += "Content-Type: text/plain\r\n"

            response += "\r\n"

            response += "403 - The requested resource type is not supported."

            s.send(response.encode("utf-8"))

    #response = "Gotcha"
    #s.send(response.encode("utf-8"))
    s.close()


def SimpleServer():
    serversocket = socket()
    host = getIPAddress()
    print("Listening on: ", host, ":8000")
    serversocket.bind((host, 8002))
    serversocket.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
    serversocket.listen()

    while True:
        print("Waiting for connection....")
        clientsocket, addr = serversocket.accept()

        print("Connnection from", addr)
        threading.Thread(target=processRequest, args=(clientsocket,addr)).start()

    serversocket.close()


SimpleServer()
