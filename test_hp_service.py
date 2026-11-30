"""Run against the service in a separate terminal."""

import zmq

from hp_service import ADDRESS


TEST_CASES = [('Damage',
  {'current_hp': 10, 'max_hp': 20, 'amount': 5, 'action': 'damage'},
  {'status': 'success', 'new_hp': 5}),
 ('Healing',
  {'current_hp': 10, 'max_hp': 20, 'amount': 5, 'action': 'heal'},
  {'status': 'success', 'new_hp': 15}),
 ('Damage floor',
  {'current_hp': 10, 'max_hp': 20, 'amount': 50, 'action': 'damage'},
  {'status': 'success', 'new_hp': 0}),
 ('Healing ceiling',
  {'current_hp': 10, 'max_hp': 20, 'amount': 50, 'action': 'heal'},
  {'status': 'success', 'new_hp': 20}),
 ('Missing', {}, {'status': 'error'}),
 ('Decimal',
  {'current_hp': 1.5, 'max_hp': 20, 'amount': 5, 'action': 'damage'},
  {'status': 'error'}),
 ('Boolean',
  {'current_hp': 10, 'max_hp': 20, 'amount': True, 'action': 'damage'},
  {'status': 'error'}),
 ('Negative',
  {'current_hp': -1, 'max_hp': 20, 'amount': 5, 'action': 'damage'},
  {'status': 'error'}),
 ('Invalid max',
  {'current_hp': 10, 'max_hp': 0, 'amount': 5, 'action': 'damage'},
  {'status': 'error'}),
 ('Above max',
  {'current_hp': 21, 'max_hp': 20, 'amount': 5, 'action': 'damage'},
  {'status': 'error'}),
 ('Zero amount',
  {'current_hp': 10, 'max_hp': 20, 'amount': 0, 'action': 'damage'},
  {'status': 'error'}),
 ('Negative amount',
  {'current_hp': 10, 'max_hp': 20, 'amount': -1, 'action': 'damage'},
  {'status': 'error'}),
 ('Unknown action',
  {'current_hp': 10, 'max_hp': 20, 'amount': 5, 'action': 'other'},
  {'status': 'error'}),
 ('Non-object request', [], {'status': 'error'})]

def run_test(context, name, request, expected):
    socket = context.socket(zmq.REQ)
    socket.setsockopt(zmq.RCVTIMEO, 2000)
    socket.setsockopt(zmq.SNDTIMEO, 2000)
    try:
        socket.connect(ADDRESS)
        socket.send_json(request)
        response = socket.recv_json()
        passed = all(response.get(key) == value for key, value in expected.items())
        if expected["status"] == "error":
            passed = passed and bool(response.get("message"))
        print(name, "PASS" if passed else "FAIL", response)
        return passed
    except zmq.ZMQError as error:
        print(name, "FAIL", error)
        return False
    finally:
        socket.close(0)


def main():
    context = zmq.Context()
    try:
        passed = sum(run_test(context, *case) for case in TEST_CASES)
    finally:
        context.term()
    print(f"Passed: {passed}/{len(TEST_CASES)}")
    return passed == len(TEST_CASES)


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
