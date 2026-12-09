from netTools import *
import threading
import os
import time
from urllib.parse import urlparse, parse_qs

WEB_ROOT = "public_html"

# Keep track of votes while the server is running.
vote_counts = {
    "Kumquats": 0,
    "Rutabagas": 0
}


def sendResponse(s, status, content_type, body):
    response = "HTTP/1.0 " + status + "\r\n"
    response += "Content-Type: " + content_type + "\r\n"
    response += "Content-Length: " + str(len(body)) + "\r\n"
    response += "Connection: close\r\n"
    response += "\r\n"

    s.sendall(response.encode("utf-8"))
    s.sendall(body)


def processRequest(s, addr):
    try:
        # Read the HTTP request headers.
        request_data = b""

        while b"\r\n\r\n" not in request_data:
            chunk = s.recv(4096)
            if not chunk:
                break
            request_data += chunk

        if not request_data:
            return

        header_end = request_data.find(b"\r\n\r\n")
        headers = request_data[:header_end].decode("utf-8")
        body = request_data[header_end + 4:]

        lines = headers.split("\r\n")
        request_line = lines[0]
        print(request_line)

        method, target, version = request_line.split(" ")

        # Find the amount of POST data expected.
        content_length = 0

        for line in lines[1:]:
            if line.lower().startswith("content-length:"):
                content_length = int(line.split(":")[1].strip())

        # Read the rest of the POST body if necessary.
        while len(body) < content_length:
            chunk = s.recv(4096)
            if not chunk:
                break
            body += chunk

        parsed_url = urlparse(target)
        resource = parsed_url.path.strip("/")
        file_path = os.path.join(WEB_ROOT, resource)

        # Extract form information from GET or POST.
        if method == "GET":
            form_data = parse_qs(parsed_url.query)

        elif method == "POST":
            form_data = parse_qs(body.decode("utf-8"))

        else:
            sendResponse(
                s,
                "405 Method Not Allowed",
                "text/plain",
                b"405 - Method not allowed."
            )
            return

        # TIME PAGE
        if resource == "Time.ss":
            current_time = time.ctime()

            page = "<HTML>"
            page += "<HEAD><TITLE> Time </TITLE></HEAD>"
            page += "<BODY>"
            page += "The current time is: " + current_time
            page += "</BODY>"
            page += "</HTML>"

            sendResponse(
                s, "200 OK", "text/html",
                page.encode("utf-8")
            )

        # GREETING PAGE
        elif resource == "Greeting.ss":
            name = form_data.get("name", [""])[0]

            page = "<HTML>"
            page += "<HEAD><TITLE> Greeting </TITLE></HEAD>"
            page += "<BODY>"

            if name:
                page += "<h1>Hello " + name + "!</h1>"

            page += "</BODY>"
            page += "</HTML>"

            sendResponse(
                s, "200 OK", "text/html",
                page.encode("utf-8")
            )

        # VOTING PAGE
        elif resource == "Vote.ss":
            choice = form_data.get("choice", [""])[0]

            if choice not in vote_counts:
                page = "<HTML><BODY>"
                page += "Please select a valid voting option."
                page += "</BODY></HTML>"

            else:
                vote_counts[choice] += 1

                page = "<HTML>"
                page += "<HEAD><TITLE> Vote </TITLE></HEAD>"
                page += "<BODY>"
                page += "<h1>Thank you for voting!</h1>"
                page += "<p>You voted for " + choice + ".</p>"
                page += "<h2>Current vote totals:</h2>"
                page += "<p>Kumquats: " + str(vote_counts["Kumquats"]) + "</p>"
                page += "<p>Rutabagas: " + str(vote_counts["Rutabagas"]) + "</p>"
                page += "</BODY>"
                page += "</HTML>"

            sendResponse(
                s, "200 OK", "text/html",
                page.encode("utf-8")
            )

        # STATIC HTML FILES
        elif resource.lower().endswith(".html"):

            if not os.path.isfile(file_path):
                sendResponse(
                    s, "404 Not Found", "text/plain",
                    b"404 - HTML file not found."
                )

            else:
                with open(file_path, "rb") as inFile:
                    data = inFile.read()

                sendResponse(s, "200 OK", "text/html", data)

        # STATIC IMAGE FILES
        elif os.path.splitext(resource)[1].lower() in [
            ".jpg", ".jpeg", ".bmp", ".png", ".gif", ".webp"
        ]:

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
                sendResponse(
                    s, "404 Not Found", "text/plain",
                    b"404 - Image not found."
                )

            else:
                with open(file_path, "rb") as inFile:
                    data = inFile.read()

                sendResponse(
                    s, "200 OK", mime_types[extension], data
                )

        # FAVICON
        elif resource.lower() == "favicon.ico":

            if not os.path.isfile(file_path):
                sendResponse(
                    s, "404 Not Found", "text/plain",
                    b"Favicon not found."
                )

            else:
                with open(file_path, "rb") as inFile:
                    data = inFile.read()

                sendResponse(
                    s, "200 OK", "image/x-icon", data
                )

        # PDF FILES
        elif resource.lower().endswith(".pdf"):

            if not os.path.isfile(file_path):
                sendResponse(
                    s, "404 Not Found", "text/plain",
                    b"404 - PDF file not found."
                )

            else:
                with open(file_path, "rb") as inFile:
                    data = inFile.read()

                sendResponse(
                    s, "200 OK", "application/pdf", data
                )

        # UNSUPPORTED RESOURCE
        else:
            sendResponse(
                s, "403 Forbidden", "text/plain",
                b"403 - Resource type not supported."
            )

    except Exception as error:
        print("Request error:", error)

    finally:
        s.close()


def SimpleServer():
    serversocket = socket()
    host = getIPAddress()

    serversocket.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
    serversocket.bind((host, 8002))
    serversocket.listen()

    print("Listening on:", host, ":8002")

    while True:
        print("Waiting for connection....")
        clientsocket, addr = serversocket.accept()

        print("Connection from", addr)

        threading.Thread(
            target=processRequest,
            args=(clientsocket, addr)
        ).start()


SimpleServer()