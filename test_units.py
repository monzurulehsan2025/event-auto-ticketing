#!/usr/bin/env python3
"""
Direct Unit Test Suite for Event Customer Support Engine
=========================================================
Tests all 5 endpoints directly via Request Handler logic.
"""

import json
import io
from main import FanSupportRequestHandler, DATASETS

class MockSocket:
    def makefile(self, *args, **kwargs):
        return io.BytesIO()

class MockServer:
    def __init__(self):
        self.server_name = "localhost"
        self.server_port = 8000

def test_endpoint(method: str, path: str, payload: dict = None):
    raw_body = json.dumps(payload).encode("utf-8") if payload else b""
    
    headers = f"{method} {path} HTTP/1.1\r\nHost: localhost\r\nContent-Type: application/json\r\nContent-Length: {len(raw_body)}\r\n\r\n".encode("utf-8")
    
    input_stream = io.BytesIO(raw_body)
    output_stream = io.BytesIO()
    
    handler = FanSupportRequestHandler.__new__(FanSupportRequestHandler)
    handler.rfile = input_stream
    handler.wfile = output_stream
    handler.client_address = ("127.0.0.1", 12345)
    handler.server = MockServer()
    handler.requestline = f"{method} {path} HTTP/1.1"
    handler.command = method
    handler.path = path
    handler.request_version = "HTTP/1.1"
    handler.headers = {
        "Content-Type": "application/json",
        "Content-Length": str(len(raw_body))
    }
    
    if method == "GET":
        handler.do_GET()
    elif method == "POST":
        handler.do_POST()
        
    output_bytes = output_stream.getvalue()
    header_part, body_part = output_bytes.split(b"\r\n\r\n", 1)
    status_line = header_part.split(b"\r\n")[0].decode("utf-8")
    status_code = int(status_line.split(" ")[1])
    response_json = json.loads(body_part.decode("utf-8"))
    
    return status_code, response_json

def run_tests():
    print("Testing Event Customer Support API Endpoints...")
    
    # 1. AI Conversations
    p1 = {
        "fan_id": "fan_892341",
        "order_id": "ord_998124",
        "query": "My concert is tonight at MetLife Stadium and I still haven't received my mobile ticket barcodes on the app. Can I get a refund or instant transfer?",
        "channel": "mobile_app",
        "session_id": "sess_7718293"
    }
    s1, r1 = test_endpoint("POST", "/api/v1/support/ai-conversations", p1)
    assert s1 == 200 and r1["deflected"] is True
    assert "_trace" in r1 and r1["_trace"]["trace_id"].startswith("trc_")
    print("✓ [1/9] POST /api/v1/support/ai-conversations PASSED (Trace ID:", r1["_trace"]["trace_id"], ")")

    # 2. Exchange Eligibility
    p2 = {
        "fan_id": "fan_892341",
        "order_id": "ord_998124",
        "reason_code": "SCHEDULE_CONFLICT",
        "requested_action": "EXCHANGE_OR_SWAP"
    }
    s2, r2 = test_endpoint("POST", "/api/v1/self-service/ticket-exchange/eligibility", p2)
    assert s2 == 200 and r2["is_eligible"] is True
    print("✓ [2/9] POST /api/v1/self-service/ticket-exchange/eligibility PASSED")

    # 3. AI Triage
    p3 = {
        "ticket_id": "sup_tk_40912",
        "fan_id": "fan_441029",
        "raw_text": "EMERGENCY: I am standing outside Madison Square Garden right now and the scanner says my ticket barcode is INVALID!",
        "event_id": "evt_msg_20260729",
        "timestamp": "2026-07-29T18:45:00Z"
    }
    s3, r3 = test_endpoint("POST", "/api/v1/ai/triage", p3)
    assert s3 == 200 and r3["urgency"] == "CRITICAL_P0"
    print("✓ [3/9] POST /api/v1/ai/triage PASSED")

    # 4. Escalations
    p4 = {
        "session_id": "sess_7718293",
        "fan_id": "fan_892341",
        "order_id": "ord_998124",
        "escalation_reason": "AI_CONFIDENCE_BELOW_THRESHOLD"
    }
    s4, r4 = test_endpoint("POST", "/api/v1/agent/escalations", p4)
    assert s4 == 200 and r4["status"] == "ASSIGNED"
    print("✓ [4/9] POST /api/v1/agent/escalations PASSED")

    # 5. Metrics Summary
    s5, r5 = test_endpoint("GET", "/api/v1/support/metrics/summary")
    assert s5 == 200 and r5["metrics"]["deflection_rate_pct"] == 72.0
    print("✓ [5/9] GET /api/v1/support/metrics/summary PASSED")

    # 6. Service Health & System Discovery
    s6, r6 = test_endpoint("GET", "/")
    assert s6 == 200 and "HEALTHY" in r6["status"]
    assert "endpoints" in r6 and len(r6["endpoints"]) == 7
    print("✓ [6/9] GET / (Service Health & System Discovery) PASSED")

    # 7. AI Harness Execution & Guardrail Flow
    p7 = {
        "fan_id": "fan_892341",
        "order_id": "ord_998124",
        "query": "Where are my mobile barcodes for tonight's concert?"
    }
    s7, r7 = test_endpoint("POST", "/api/v1/ai/harness/execute", p7)
    assert s7 == 200 and r7["status"] == "SUCCESS"
    assert r7["classified_intent"] == "TICKET_DELIVERY_INQUIRY"
    print("✓ [7/9] POST /api/v1/ai/harness/execute PASSED")

    # 8. AI Harness Benchmarks Evaluation
    s8, r8 = test_endpoint("GET", "/api/v1/ai/harness/benchmarks")
    assert s8 == 200 and r8["total_benchmarks"] == 3
    assert r8["pass_rate_pct"] == 100.0
    print("✓ [8/9] GET /api/v1/ai/harness/benchmarks PASSED")

    # 9. Invalid Route & 404 Error Handling
    s9, r9 = test_endpoint("GET", "/api/v1/unknown/endpoint")
    assert s9 == 404 and r9["error"] == "Endpoint not found"
    assert r9["path"] == "/api/v1/unknown/endpoint"
    assert "_trace" in r9
    print("✓ [9/9] GET /api/v1/unknown/endpoint (404 Error Handling) PASSED")

    print("\nALL 9 RESTful & AI HARNESS ENDPOINT UNIT TESTS PASSED SUCCESSFULLY!")

if __name__ == "__main__":
    run_tests()


