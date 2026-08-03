#!/usr/bin/env python3
"""
Unit Test Suite for AI Agent Harness & Guardrails
=================================================
Tests safety guardrails, intent classification, tool invocation, and benchmark evaluation.
"""

from ai_harness import AIHarness, AIGuardrails

def run_harness_tests():
    print("Testing AI Agent Harness & Safety Guardrails...")

    # 1. Test PII Scrubbing Guardrail
    raw_query_pii = "Please refund my card 4111 2222 3333 4444 and call me at +1 (555) 019-2834."
    clean_query = AIGuardrails.sanitize_pii(raw_query_pii)
    assert "[REDACTED_PAYMENT_CARD]" in clean_query
    assert "[REDACTED_PHONE]" in clean_query
    print("✓ [1/5] PII Scrubbing Guardrail PASSED")

    # 2. Test Emergency Detection Guardrail
    raw_emergency = "Scanner error: Invalid barcode at doors closing!"
    is_emergency = AIGuardrails.check_emergency_triggers(raw_emergency)
    assert is_emergency is True
    print("✓ [2/5] Emergency Detection Guardrail PASSED")

    # 3. Test Harness Flow Execution
    harness = AIHarness()
    harness.register_tool("ai_conversations", lambda p: {"ai_message": "Ticket delivery verified."})
    
    result = harness.execute_harness_flow({
        "fan_id": "fan_test",
        "order_id": "ord_test",
        "query": "Where are my mobile barcodes for tonight's concert?"
    })
    
    assert result["status"] == "SUCCESS"
    assert result["classified_intent"] == "TICKET_DELIVERY_INQUIRY"
    assert result["deflected"] is True
    print("✓ [3/5] AI Harness Flow Execution PASSED")

    # 4. Test AI Harness Benchmark Evaluation Suite
    benchmarks = harness.run_benchmark_evals()
    assert benchmarks["total_benchmarks"] == 3
    assert benchmarks["pass_rate_pct"] == 100.0
    print(f"✓ [4/5] AI Harness Benchmark Evals PASSED ({benchmarks['pass_rate_pct']}% Pass Rate)")

    # 5. Test Emergency Gate Routing Harness Flow
    emergency_result = harness.execute_harness_flow({
        "fan_id": "fan_emerg",
        "order_id": "ord_emerg",
        "query": "Scanner error: Invalid barcode at doors closing!"
    })
    assert emergency_result["status"] == "SUCCESS"
    assert emergency_result["is_emergency"] is True
    assert emergency_result["deflected"] is False
    assert emergency_result["classified_intent"] == "VENUE_ENTRY_BARCODE_FAILURE"
    print("✓ [5/5] Emergency Gate Routing Harness Flow PASSED")

    print("\nALL AI HARNESS UNIT TESTS PASSED SUCCESSFULLY!")

if __name__ == "__main__":
    run_harness_tests()
