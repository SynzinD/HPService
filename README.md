# Hit Point Service

This microservice uses ZeroMQ REQ/REP and JSON for the Character Tracker project.

## Setup and testing

Install dependencies: `python -m pip install -r requirements.txt`.

Run `python hp_service.py` in one terminal. In another terminal run `python test_hp_service.py`. Stop the service with Ctrl+C.

## Communication contract

Connect to `tcp://127.0.0.1:5555` using a ZeroMQ REQ socket. Send one JSON request and receive one JSON reply before sending another request.

Send `{"current_hp":10,"max_hp":20,"amount":5,"action":"damage"}`. Actions: `damage`, `heal`. Success: `{"status":"success","new_hp":5}`. HP must be integers; maximum and amount must be positive; current HP must be within bounds.

Errors return `{"status":"error","message":"description of problem"}`.

## Example client

```python
import zmq

context = zmq.Context()
socket = context.socket(zmq.REQ)
socket.setsockopt(zmq.RCVTIMEO, 2000)
socket.setsockopt(zmq.SNDTIMEO, 2000)
try:
    socket.connect("tcp://127.0.0.1:5555")
    socket.send_json({'current_hp': 10, 'max_hp': 20, 'amount': 5, 'action': 'damage'})
    print(socket.recv_json())
finally:
    socket.close(0)
    context.term()
```

The main program owns character data. Only save successful results. The service does not modify character files.
