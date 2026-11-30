"""Hit Point Service: receive JSON requests and return JSON responses."""

import zmq


ADDRESS = "tcp://127.0.0.1:5555"


def error(message):
    return {"status": "error", "message": message}


def validate_hp(request):
    """Return an error message if the HP request is invalid."""
    fields = ("current_hp", "max_hp", "amount", "action")
    if not isinstance(request, dict) or any(key not in request for key in fields):
        return "Missing HP information."
    current_hp = request["current_hp"]
    max_hp = request["max_hp"]
    amount = request["amount"]
    if any(type(value) is not int for value in (current_hp, max_hp, amount)):
        return "HP values must be whole numbers."
    if max_hp <= 0 or not 0 <= current_hp <= max_hp or amount <= 0:
        return "Invalid HP values."
    if request["action"] not in ("damage", "heal"):
        return "Unknown action."
    return None


def calculate_hp(request):
    """Calculate HP while keeping it within the allowed range."""
    message = validate_hp(request)
    if message:
        return error(message)
    current_hp = request["current_hp"]
    amount = request["amount"]
    if request["action"] == "damage":
        new_hp = max(0, current_hp - amount)
    else:
        new_hp = min(request["max_hp"], current_hp + amount)
    return {"status": "success", "new_hp": new_hp}


def main():
    context = zmq.Context()
    socket = context.socket(zmq.REP)
    try:
        socket.bind(ADDRESS)
        print("Hit Point Service running at", ADDRESS)
        while True:
            try:
                request = socket.recv_json()
            except (ValueError, UnicodeError):
                response = error("Invalid JSON request.")
            else:
                response = calculate_hp(request)
            socket.send_json(response)
    except KeyboardInterrupt:
        print("Service stopped.")
    finally:
        socket.close(0)
        context.term()


if __name__ == "__main__":
    main()
