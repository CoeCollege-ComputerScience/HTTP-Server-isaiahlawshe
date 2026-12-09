import OOServer

html = """
<html>
<head>
    <title>Light Switch</title>
</head>
<body>
    <h1>Light Switch</h1>
    **Content**
</body>
</html>
"""

s = OOServer.Server()


@s.endpoint("/light/on")
def turnOn():
    body = '<p>The light is ON!</p>'
    body += '<a href="/light/off">Turn Off</a>'
    body += '<p><img src="/light_on.jpg" width="200"></p>'
    lightpage = html.replace("**Content**", body)
    return lightpage


@s.endpoint("/light/off")
def turnOff():
    body = '<p>The light is OFF!</p>'
    body += '<a href="/light/on">Turn On</a>'
    body += '<p><img src="/light_off.jpg" width="200"></p>'
    lightpage = html.replace("**Content**", body)
    return lightpage


s.run()