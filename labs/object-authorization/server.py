"""A tiny accounts API with a broken object level authorization flaw.

    python3 server.py            # vulnerable
    python3 server.py --fixed    # ownership enforced

Standard library only. It listens on localhost and all data is made up.
"""
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ACCOUNTS = {
    1001: {"id": 1001, "owner": "amara", "balance": 184500},
    1002: {"id": 1002, "owner": "tunde", "balance": 2340000},
    1003: {"id": 1003, "owner": "zainab", "balance": 67250},
}
TOKENS = {"amara-token": "amara", "tunde-token": "tunde"}


def find_account_vulnerable(account_id, user):
    # The caller is known, but nobody asks whether the account is theirs.
    return ACCOUNTS.get(account_id)


def find_account_fixed(account_id, user):
    account = ACCOUNTS.get(account_id)
    if account is None or account["owner"] != user:
        return None
    return account


def make_handler(find_account):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            token = self.headers.get("Authorization", "").removeprefix("Bearer ")
            user = TOKENS.get(token)
            if user is None:
                return self.reply(401, {"error": "sign in first"})

            prefix, _, raw_id = self.path.rpartition("/")
            if prefix != "/accounts" or not (raw_id.isascii() and raw_id.isdigit()):
                return self.reply(404, {"error": "not found"})

            account = find_account(int(raw_id), user)
            if account is None:
                return self.reply(404, {"error": "not found"})
            self.reply(200, account)

        def reply(self, status, body):
            data = json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass

    return Handler


if __name__ == "__main__":
    fixed = "--fixed" in sys.argv[1:]
    handler = make_handler(find_account_fixed if fixed else find_account_vulnerable)
    print(f"{'Fixed' if fixed else 'Vulnerable'} API on http://127.0.0.1:8000", flush=True)
    ThreadingHTTPServer(("127.0.0.1", 8000), handler).serve_forever()
