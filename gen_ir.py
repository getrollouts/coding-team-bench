import base64, sys
data = sys.stdin.buffer.read()
with open("clubadmin/input_reader.py", "wb") as f:
    f.write(base64.b64decode(data))
print("Done")
