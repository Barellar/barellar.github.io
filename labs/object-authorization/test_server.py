"""Run with: python3 -m unittest -v"""
import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from server import find_account_fixed, find_account_vulnerable, make_handler


class ApiCase(unittest.TestCase):
    def start(self, find_account):
        server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(find_account))
        threading.Thread(target=server.serve_forever, args=(0.02,), daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.base = f"http://127.0.0.1:{server.server_port}"

    def get(self, path, token="amara-token"):
        request = Request(self.base + path, headers={"Authorization": f"Bearer {token}"})
        try:
            with urlopen(request, timeout=5) as response:
                return response.status, json.load(response)
        except HTTPError as error:
            with error:
                return error.code, json.load(error)


class Vulnerable(ApiCase):
    def setUp(self):
        self.start(find_account_vulnerable)

    def test_leaks_another_customers_account(self):
        status, body = self.get("/accounts/1002")
        self.assertEqual((status, body["owner"]), (200, "tunde"))


class Fixed(ApiCase):
    def setUp(self):
        self.start(find_account_fixed)

    def test_owner_can_read_own_account(self):
        self.assertEqual(self.get("/accounts/1001")[0], 200)
        self.assertEqual(self.get("/accounts/1002", "tunde-token")[0], 200)

    def test_other_customers_accounts_are_refused(self):
        for account_id in (1002, 1003):
            with self.subTest(account_id=account_id):
                self.assertEqual(self.get(f"/accounts/{account_id}")[0], 404)

    def test_refusal_does_not_reveal_that_the_account_exists(self):
        self.assertEqual(self.get("/accounts/1002"), self.get("/accounts/9999"))

    def test_unknown_token_is_rejected(self):
        self.assertEqual(self.get("/accounts/1001", "nope")[0], 401)


if __name__ == "__main__":
    unittest.main()
