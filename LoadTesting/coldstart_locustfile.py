# ============================================================
# C.3 Locustfile Cold Start Testing (coldstart_locustfile.py)
# ============================================================
#
# Khusus untuk pengujian cold start Cloud Run.
# Timeout diperbesar ke 120 detik karena cold start penuh
# dapat memakan waktu hingga 49 detik (chain reaction cold start).

from locust import HttpUser, task, between


class ColdStartUser(HttpUser):
    wait_time = between(1, 1)

    @task(10)
    def browse_homepage(self):
        self.client.get("/", timeout=120)

    @task(5)
    def view_product(self):
        self.client.get("/product/OLJCESPC7Z", timeout=120)

    @task(3)
    def add_to_cart(self):
        self.client.post("/cart", {
            "product_id": "OLJCESPC7Z",
            "quantity": 1
        }, timeout=120)

    @task(3)
    def view_cart(self):
        self.client.get("/cart", timeout=120)

    @task(1)
    def checkout(self):
        self.client.post("/cart/checkout", {
            "email": "test@example.com",
            "street_address": "123 Test St",
            "zip_code": "12345",
            "city": "Test City",
            "state": "TS",
            "country": "US",
            "credit_card_number": "4432-8015-6152-0454",
            "credit_card_expiration_month": "1",
            "credit_card_expiration_year": "2030",
            "credit_card_cvv": "672"
        }, timeout=120)