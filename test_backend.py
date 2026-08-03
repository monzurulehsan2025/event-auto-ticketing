#!/usr/bin/env python3
"""
Test Suite for Event Customer Support Engine Backend
===================================================
Verifies all 5 RESTful API endpoints.
"""

import json
import time
import subprocess
import urllib.request
import urllib.parse
import sys

BASE_URL = "http://localhost:8088"

def make_request(method: str, path: str, payload: dict = None):
    url = f"{BASE_URL}{path}"
    headers = {"Content-Type": "application/json"}
    
    data = None
    if payload:
        data = json.dumps(payload).encode("utf-8")
        
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    
    with urllib.request.urlopen(req) as response:
        status_code = response.getcode()
        body = response.read().decode("utf-8")
        return status_code, json.loads(body)

def run_tests():
    print("Starting backend server process on port 8088...")
    proc = subprocess.Popen([sys.executable, "main.py", "8088"])
    time.sleep(1.5)  # Allow server time to bind and listen
    
    tests_passed = 0
    total_tests = 7
    
    try:
        # Test 1: POST /api/v1/support/ai-conversations
        print("\n[Test 1/7] Testing POST /api/v1/support/ai-conversations ...")
        payload_1 = {
            "fan_id": "fan_892341",
            "order_id": "ord_998124",
            "query": "My concert is tonight at MetLife Stadium and I still haven't received my mobile ticket barcodes on the app. Can I get a refund or instant transfer?",
            "channel": "mobile_app",
            "session_id": "sess_7718293"
        }
        status, res1 = make_request("POST", "/api/v1/support/ai-conversations", payload_1)
        assert status == 200, f"Expected status 200, got {status}"
        assert res1["deflected"] is True
        assert res1["intent"] == "TICKET_DELIVERY_INQUIRY"
        print(" -> PASSED! AI deflection message returned with confidence score:", res1["confidence_score"])
        tests_passed += 1

        # Test 2: POST /api/v1/self-service/ticket-exchange/eligibility
        print("\n[Test 2/7] Testing POST /api/v1/self-service/ticket-exchange/eligibility ...")
        payload_2 = {
            "fan_id": "fan_892341",
            "order_id": "ord_998124",
            "reason_code": "SCHEDULE_CONFLICT",
            "requested_action": "EXCHANGE_OR_SWAP"
        }
        status, res2 = make_request("POST", "/api/v1/self-service/ticket-exchange/eligibility", payload_2)
        assert status == 200, f"Expected status 200, got {status}"
        assert res2["is_eligible"] is True
        assert len(res2["eligible_options"]) >= 2
        print(" -> PASSED! Self-service exchange options:", [opt["type"] for opt in res2["eligible_options"]])
        tests_passed += 1

        # Test 3: POST /api/v1/ai/triage
        print("\n[Test 3/7] Testing POST /api/v1/ai/triage ...")
        payload_3 = {
            "ticket_id": "sup_tk_40912",
            "fan_id": "fan_441029",
            "raw_text": "EMERGENCY: I am standing outside Madison Square Garden right now and the scanner says my ticket barcode is INVALID! The doors are closing in 15 minutes!",
            "event_id": "evt_msg_20260729",
            "timestamp": "2026-07-29T18:45:00Z"
        }
        status, res3 = make_request("POST", "/api/v1/ai/triage", payload_3)
        assert status == 200, f"Expected status 200, got {status}"
        assert res3["urgency"] == "CRITICAL_P0"
        assert res3["primary_intent"] == "VENUE_ENTRY_BARCODE_FAILURE"
        print(" -> PASSED! Priority triaged to:", res3["recommended_routing"]["queue_id"])
        tests_passed += 1

        # Test 4: POST /api/v1/agent/escalations
        print("\n[Test 4/7] Testing POST /api/v1/agent/escalations ...")
        payload_4 = {
            "session_id": "sess_7718293",
            "fan_id": "fan_892341",
            "order_id": "ord_998124",
            "escalation_reason": "AI_CONFIDENCE_BELOW_THRESHOLD",
            "transcript_snippet": [
                {"sender": "fan", "message": "The countdown timer finished but the barcode is showing error code 404."},
                {"sender": "ai_agent", "message": "Let me connect you with a live gate resolution specialist right away."}
            ]
        }
        status, res4 = make_request("POST", "/api/v1/agent/escalations", payload_4)
        assert status == 200, f"Expected status 200, got {status}"
        assert res4["status"] == "ASSIGNED"
        assert "assigned_agent" in res4
        print(" -> PASSED! Escalated to agent:", res4["assigned_agent"]["name"])
        tests_passed += 1

        # Test 5: GET /api/v1/support/metrics/summary
        print("\n[Test 5/7] Testing GET /api/v1/support/metrics/summary ...")
        status, res5 = make_request("GET", "/api/v1/support/metrics/summary")
        assert status == 200, f"Expected status 200, got {status}"
        assert res5["metrics"]["deflection_rate_pct"] == 72.0
        print(" -> PASSED! Support Engine 24h Deflection Rate:", res5["metrics"]["deflection_rate_pct"], "%")
        tests_passed += 1

        # Test 6: GET / (Root Service Health & Discovery)
        print("\n[Test 6/7] Testing GET / (Root Service Health & Discovery) ...")
        status, res6 = make_request("GET", "/")
        assert status == 200, f"Expected status 200, got {status}"
        assert res6["status"] == "HEALTHY"
        assert len(res6["endpoints"]) == 7
        print(" -> PASSED! Root Health Service Status:", res6["status"])
        tests_passed += 1

        # Test 7: POST /api/v1/ai/harness/execute
        print("\n[Test 7/7] Testing POST /api/v1/ai/harness/execute ...")
        payload_7 = {
            "fan_id": "fan_892341",
            "order_id": "ord_998124",
            "query": "Where are my mobile barcodes for tonight's concert?"
        }
        status, res7 = make_request("POST", "/api/v1/ai/harness/execute", payload_7)
        assert status == 200, f"Expected status 200, got {status}"
        assert res7["status"] == "SUCCESS"
        assert res7["classified_intent"] == "TICKET_DELIVERY_INQUIRY"
        assert res7["deflected"] is True
        print(" -> PASSED! AI Harness classified intent:", res7["classified_intent"])
        tests_passed += 1

    finally:
        print("\nTerminating backend test server process...")
        proc.terminate()
        proc.wait()

    print(f"\n==========================================")
    print(f"🎉 ALL {tests_passed}/{total_tests} API ENDPOINT TESTS PASSED SUCCESSFULLY!")
    print(f"==========================================")

if __name__ == "__main__":
    run_tests()

