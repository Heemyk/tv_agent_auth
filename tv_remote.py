from websocket import create_connection
import base64, json, ssl

ip = "10.113.236.116"
name = base64.b64encode(b"laptop-agent").decode()
token = ""  # Leave empty for first connection, TV will provide one

# Build URL with token parameter
if token:
    url = f"wss://{ip}:8002/api/v2/channels/samsung.remote.control?name={name}&token={token}"
else:
    url = f"wss://{ip}:8002/api/v2/channels/samsung.remote.control?name={name}"

print("Connecting to", url)
ws = create_connection(url, timeout=10, sslopt={"cert_reqs": ssl.CERT_NONE})
print("Connected! Waiting for response from TV...")
print("(Check your TV screen - you may need to accept a connection request!)")

try:
    response = ws.recv()
    print("Received:", response)
    
    # Parse the response
    response_data = json.loads(response)
    
    if response_data.get("event") == "ms.channel.connect":
        print("✓ Successfully connected!")
        if "token" in response_data.get("data", {}):
            print(f"Save this token for future connections: {response_data['data']['token']}")
    elif response_data.get("event") == "ms.channel.unauthorized":
        print("✗ Unauthorized - Check TV screen for authorization popup!")
    else:
        print(f"Got event: {response_data.get('event')}")
        
except Exception as e:
    print(f"Error receiving response: {e}")
    print("This might mean the TV is waiting for you to accept the connection on the TV screen.")
    ws.close()
    exit(1)

# send a test key (only if we got here successfully)
print("\nSending test command: Volume Up")
payload = {
  "method": "ms.remote.control",
  "params": {
    "Cmd": "Click",
    "DataOfCmd": "KEY_VOLUP",
    "Option": "false",
    "TypeOfRemote": "SendRemoteKey"
  }
}
ws.send(json.dumps(payload))
print("Command sent!")
ws.close()
print("Connection closed.")
