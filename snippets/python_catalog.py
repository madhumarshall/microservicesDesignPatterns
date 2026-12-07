from __future__ import annotations

from snippets.common import source


PYTHON_SNIPPETS: dict[str, str] = {
    "bounded_context": source("""
        class SalesCustomer:
            def __init__(self, customer_id, lead_score):
                self.id, self.lead_score = customer_id, lead_score

        class BillingCustomer:
            def __init__(self, customer_id, tax_id):
                self.id, self.tax_id = customer_id, tax_id

        sales = SalesCustomer("C1", 90)
        billing = BillingCustomer("C1", "TAX-7")
        print(sales.lead_score, billing.tax_id)
    """),
    "api_gateway": source("""
        services = {
            "/orders": lambda: "orders-service",
            "/users": lambda: "user-service",
        }

        def gateway(path, token):
            if token != "valid":
                return 401, "unauthorized"
            route = services.get(path)
            return (200, route()) if route else (404, "not found")

        print(gateway("/orders", "valid"))
    """),
    "bff": source("""
        def profile_service(user_id):
            return {"id": user_id, "name": "Madhu"}

        def order_service(user_id):
            return [{"id": "O1", "status": "paid"}]

        def mobile_bff(user_id):
            profile = profile_service(user_id)
            return {"name": profile["name"], "orders": order_service(user_id)}

        print(mobile_bff("U1"))
    """),
    "strangler_fig": source("""
        migrated = {"/orders/new"}

        def legacy(path):
            return f"legacy handled {path}"

        def new_service(path):
            return f"new service handled {path}"

        def route(path):
            return new_service(path) if path in migrated else legacy(path)

        print(route("/orders/new"))
        print(route("/orders/old"))
    """),
    "request_reply": source("""
        import json

        def inventory_service(request):
            return {"available": request["sku"] in {"BOOK"}}

        def checkout(request, timeout_ms=500):
            if timeout_ms <= 0:
                raise TimeoutError("deadline expired")
            return json.dumps(inventory_service(request))

        print(checkout({"sku": "BOOK"}))
    """),
    "async_messaging": source("""
        from collections import deque

        queue = deque()

        def publish(message):
            queue.append(message)
            return message["id"]

        def worker():
            message = queue.popleft()
            print("processed", message)

        publish({"id": "M1", "type": "OrderCreated"})
        worker()
    """),
    "publish_subscribe": source("""
        subscribers = {}

        def subscribe(topic, handler):
            subscribers.setdefault(topic, []).append(handler)

        def publish(topic, event):
            for handler in subscribers.get(topic, []):
                handler(event)

        subscribe("OrderCreated", lambda event: print("email", event))
        subscribe("OrderCreated", lambda event: print("analytics", event))
        publish("OrderCreated", {"order_id": "O1"})
    """),
    "saga_choreography": source("""
        events = []

        def handle(event):
            events.append(event)
            if event == "OrderCreated":
                handle("InventoryReserved")
            elif event == "InventoryReserved":
                handle("PaymentCharged")

        handle("OrderCreated")
        print(events)
    """),
    "database_per_service": source("""
        order_db = {"O1": {"status": "created"}}
        billing_db = {"I1": {"order_id": "O1", "amount": 20}}

        def order_view(order_id):
            return {
                "order": order_db[order_id],
                "billing": billing_db["I1"],
            }

        print(order_view("O1"))
    """),
    "transactional_outbox": source("""
        database = {"orders": [], "outbox": []}

        def create_order(order):
            transaction = (order, {"type": "OrderCreated", "order_id": order["id"]})
            database["orders"].append(transaction[0])
            database["outbox"].append(transaction[1])

        def relay():
            while database["outbox"]:
                print("publish", database["outbox"].pop(0))

        create_order({"id": "O1"})
        relay()
    """),
    "saga_orchestration": source("""
        class CheckoutSaga:
            def __init__(self):
                self.steps = [self.reserve, self.charge, self.ship]

            def reserve(self): print("inventory reserved"); return True
            def charge(self): print("payment charged"); return True
            def ship(self): print("shipment scheduled"); return True

            def run(self):
                for step in self.steps:
                    if not step():
                        print("compensate")
                        return False
                return True

        print(CheckoutSaga().run())
    """),
    "cqrs": source("""
        write_store = {}
        read_model = []

        def place_order(order_id):
            write_store[order_id] = {"status": "created"}
            read_model.append({"id": order_id, "label": "New order"})

        place_order("O1")
        print(write_store, read_model)
    """),
    "event_sourcing": source("""
        events = [
            {"type": "OrderCreated", "order_id": "O1"},
            {"type": "OrderPaid", "order_id": "O1"},
        ]

        def rebuild(stream):
            state = {}
            for event in stream:
                if event["type"] == "OrderCreated":
                    state["status"] = "created"
                elif event["type"] == "OrderPaid":
                    state["status"] = "paid"
            return state

        print(rebuild(events))
    """),
    "idempotent_consumer": source("""
        processed = set()
        applied = []

        def consume(message):
            if message["id"] in processed:
                return "duplicate skipped"
            applied.append(message["order_id"])
            processed.add(message["id"])
            return "applied"

        message = {"id": "M1", "order_id": "O1"}
        print(consume(message), consume(message), applied)
    """),
    "circuit_breaker": source("""
        class CircuitBreaker:
            def __init__(self, threshold=2):
                self.failures, self.threshold = 0, threshold

            def call(self, operation):
                if self.failures >= self.threshold:
                    return "circuit open: fast fail"
                try:
                    return operation()
                except Exception:
                    self.failures += 1
                    return "failure recorded"

        breaker = CircuitBreaker()
        print(breaker.call(lambda: 1 / 0))
        print(breaker.call(lambda: 1 / 0))
        print(breaker.call(lambda: "should not run"))
    """),
    "retry_backoff": source("""
        import random

        attempts = 0

        def unstable():
            global attempts
            attempts += 1
            if attempts < 3:
                raise OSError("temporary")
            return "ok"

        def retry(operation):
            for attempt in range(4):
                try:
                    return operation()
                except OSError:
                    delay = (2 ** attempt) + random.random()
                    print(f"retry {attempt + 1}, delay {delay:.2f}")
            raise RuntimeError("retry budget exhausted")

        print(retry(unstable))
    """),
    "timeout": source("""
        import time

        def call_with_deadline(operation, timeout_seconds):
            started = time.monotonic()
            result = operation()
            if time.monotonic() - started > timeout_seconds:
                raise TimeoutError("deadline exceeded")
            return result

        print(call_with_deadline(lambda: "quick", 0.1))
    """),
    "bulkhead": source("""
        from concurrent.futures import ThreadPoolExecutor

        orders = ThreadPoolExecutor(max_workers=2)
        reports = ThreadPoolExecutor(max_workers=1)
        print(orders.submit(lambda: "order work").result())
        print(reports.submit(lambda: "report work").result())
        orders.shutdown()
        reports.shutdown()
    """),
    "rate_limiting": source("""
        import time

        class TokenBucket:
            def __init__(self, capacity, refill_per_second):
                self.capacity = capacity
                self.tokens = capacity
                self.refill = refill_per_second
                self.updated = time.monotonic()

            def allow(self):
                now = time.monotonic()
                self.tokens = min(self.capacity, self.tokens + (now - self.updated) * self.refill)
                self.updated = now
                if self.tokens < 1:
                    return False
                self.tokens -= 1
                return True

        limiter = TokenBucket(2, 0.1)
        print([limiter.allow(), limiter.allow(), limiter.allow()])
    """),
    "idempotency": source("""
        results = {}

        def place_order(idempotency_key, order):
            if idempotency_key in results:
                return "same response", results[idempotency_key]
            result = {"order_id": "O-" + str(len(results) + 1), **order}
            results[idempotency_key] = result
            return "created", result

        print(place_order("K1", {"amount": 20}))
        print(place_order("K1", {"amount": 20}))
    """),
    "service_discovery": source("""
        registry = {
            "order-service": ["10.0.0.10:8080", "10.0.0.11:8080"],
        }

        def resolve(service):
            healthy = registry.get(service, [])
            return healthy[0] if healthy else None

        print(resolve("order-service"))
    """),
    "sidecar": source("""
        class BusinessService:
            def handle(self, request):
                return request.upper()

        class TelemetrySidecar:
            def invoke(self, service, request):
                print("trace started")
                result = service.handle(request)
                print("trace ended")
                return result

        print(TelemetrySidecar().invoke(BusinessService(), "order"))
    """),
    "external_config": source("""
        import os

        def load_config():
            return {
                "timeout_ms": int(os.getenv("SERVICE_TIMEOUT_MS", "500")),
                "endpoint": os.getenv("SERVICE_ENDPOINT", "http://local"),
            }

        print(load_config())
    """),
    "blue_green_canary": source("""
        def route(user_id, canary_percent=10):
            bucket = sum(map(ord, user_id)) % 100
            return "candidate" if bucket < canary_percent else "stable"

        print(route("user-1"))
        print(route("user-99"))
    """),
    "distributed_tracing": source("""
        import uuid

        def child(span_name, trace_id):
            return {"trace_id": trace_id, "span": span_name}

        trace_id = uuid.uuid4().hex
        spans = [child("gateway", trace_id), child("orders", trace_id)]
        print([span["trace_id"] for span in spans])
    """),
    "health_check": source("""
        database_ready = True

        def liveness():
            return {"status": "alive"}

        def readiness():
            return {"status": "ready" if database_ready else "not_ready"}

        print(liveness(), readiness())
    """),
    "centralized_auth": source("""
        class Token:
            def __init__(self, subject, scopes):
                self.subject, self.scopes = subject, set(scopes)

        def authorize(token, required_scope):
            if required_scope not in token.scopes:
                return "forbidden"
            return f"authorized {token.subject}"

        token = Token("user-1", {"orders:read"})
        print(authorize(token, "orders:read"))
    """),
    "cache_aside": source("""
        cache = {}
        database = {"P1": {"name": "Book"}}

        def product(product_id):
            if product_id in cache:
                return "cache", cache[product_id]
            value = database[product_id]
            cache[product_id] = value
            return "database", value

        print(product("P1"))
        print(product("P1"))
    """),
}


def python_snippet(pattern_id: str) -> str:
    try:
        return PYTHON_SNIPPETS[pattern_id]
    except KeyError as exc:
        raise ValueError(f"No Python snippet for {pattern_id!r}") from exc
