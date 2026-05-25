# Task 2 — API Assessment Answers

Since the exact Swagger/ReDoc specification was not available at the time of writing, these answers are based on a standard e-commerce API aligned with the SauceDemo context used elsewhere in this assessment.

## Part A — Risk-based API test design

The top three most critical API test scenarios for an e-commerce platform:

### 1. Authenticate / Login User
- **Endpoint and method:** `POST /api/v1/login`
- **Why it is critical:** If users cannot log in, they cannot access their order history or make authenticated purchases. This blocks the critical path to revenue and creates severe customer frustration.
- **Preconditions and request data:**
  - *Preconditions:* A registered user account exists.
  - *Request data:*
    - Headers: `Content-Type: application/json`
    - Payload: `{"username": "standard_user", "password": "secret_password"}`
- **Assertions:**
  - *Status:* `200 OK`
  - *Schema/fields:* Response must contain a `token` (string) and `user_id`.
  - *Business rules:* The returned token must be valid and successfully grant access to protected endpoints.
- **Negative case:** Submitting incorrect credentials. Expected error behaviour: `401 Unauthorized`.

### 2. Add Item to Cart
- **Endpoint and method:** `POST /api/v1/cart/items`
- **Why it is critical:** Adding items to the cart is the core action before checkout. If this fails, no sales can be made, directly impacting the business's bottom line.
- **Preconditions and request data:**
  - *Preconditions:* The user has a valid session/token, and the target `product_id` has available inventory.
  - *Request data:*
    - Headers: `Authorization: Bearer <token>`, `Content-Type: application/json`
    - Payload: `{"product_id": "12345", "quantity": 1}`
- **Assertions:**
  - *Status:* `200 OK` (or `201 Created`)
  - *Schema/fields:* Response must contain `cart_id`, an `items` array (containing the added product), and `total_price`.
  - *Business rules:* The item count and the cart's `total_price` should correctly increase based on the added product's price.
- **Negative case:** Attempting to add a product that is out of stock. Expected error behaviour: `409 Conflict` (or `422 Unprocessable Entity`) with an "out of stock" message.

### 3. Process Checkout / Payment
- **Endpoint and method:** `POST /api/v1/checkout/process`
- **Why it is critical:** This is the final step of the funnel. Failure here means lost revenue, potential "ghost charges" (charging a card without creating an order), and significant brand damage.
- **Preconditions and request data:**
  - *Preconditions:* The user has a non-empty cart and provides valid payment/shipping details.
  - *Request data:*
    - Headers: `Authorization: Bearer <token>`, `Content-Type: application/json`
    - Payload: `{"cart_id": "cart_888", "payment_method_id": "pm_999", "shipping_address": {...}}`
- **Assertions:**
  - *Status:* `200 OK` (or `201 Created`)
  - *Schema/fields:* Response contains `order_id`, `status: "CONFIRMED"`, and `transaction_id`.
  - *Business rules:* The cart must be emptied, inventory must be decremented, and the order must be linked to the user's account.
- **Negative case:** Payment card is declined (e.g. insufficient funds). Expected error behaviour: `402 Payment Required` with a descriptive error code.

---

## Part B — Execute or demonstrate one scenario

**Automation path (code)** — demonstrating Scenario 2 (Add Item to Cart) using Python and `requests`:

```python
import os
import requests


def test_add_item_to_cart_success():
    base_url = os.getenv("API_BASE_URL", "https://api.example.com/v1")
    token = os.getenv("TEST_USER_TOKEN")

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {"product_id": "prod_123", "quantity": 1}

    response = requests.post(
        f"{base_url}/cart/items", headers=headers, json=payload, timeout=10
    )

    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    assert "cart_id" in data
    assert any(item["product_id"] == "prod_123" for item in data["items"])
    assert data["total_price"] > 0


def test_add_item_to_cart_out_of_stock():
    base_url = os.getenv("API_BASE_URL", "https://api.example.com/v1")
    token = os.getenv("TEST_USER_TOKEN")

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {"product_id": "prod_out_of_stock", "quantity": 1}

    response = requests.post(
        f"{base_url}/cart/items", headers=headers, json=payload, timeout=10
    )

    assert response.status_code == 422  # or 409
    assert response.json().get("error_code") == "OUT_OF_STOCK"
```

**CI stability considerations:**
1. **Dynamic values:** Handled via environment variables (`API_BASE_URL`, `TEST_USER_TOKEN`) so the same test code can run seamlessly across Dev, Staging, and Production.
2. **State management:** A setup/teardown fixture must be used to ensure the user's cart is explicitly emptied before the test starts, avoiding cross-test state bleed.
3. **Resilience:** Wrap API calls in a retry mechanism (for example the `tenacity` library) to automatically retry on transient `502` or `504` network blips in the CI pipeline.

---

## Part C — Contract awareness

A breaking API change would be modifying the data type of a critical field, such as changing `order_id` in a checkout response from a string (`"12345"`) to an integer (`12345`). This would immediately break a consumer (like a mobile app or web frontend) that strictly expects a string and attempts to call string-specific methods on it (e.g. `.length` or `.substring()`), causing a runtime crash. A consumer contract test (using a tool like Pact) could detect this by explicitly defining the expected schema in a shared contract file; during the API provider's CI pipeline, a test would verify the provider's output against the consumer's contract, instantly failing the build when the provider attempts to return an integer instead of the agreed-upon string.
