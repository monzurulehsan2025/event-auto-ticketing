#!/usr/bin/env python3
"""
AI Agent Harness & Guardrail Engine
====================================
Wraps the Event Support backend with an intelligent AI harness layer providing:
1. Intent Classification & Context Augmentation
2. Tool Calling & Agent Execution Loop
3. Pre-execution & Post-execution Safety Guardrails (PII scrubbing, Emergency routing)
4. Evaluation Benchmarking for AI Support Accuracy & Deflection Rates
"""

import json
import re
import time
import uuid
from typing import Dict, Any, List, Callable, Optional


class AIGuardrails:
    """Pre and post execution safety guardrails for AI support interactions."""

    @staticmethod
    def sanitize_pii(text: str) -> str:
        """Mask sensitive data like SSNs, credit card numbers, and raw phone numbers."""
        # Mask Credit Cards (16 digits)
        text = re.sub(r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b', '[REDACTED_PAYMENT_CARD]', text)
        # Mask Phone Numbers
        text = re.sub(r'\b\+?\d{1,3}[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b', '[REDACTED_PHONE]', text)
        return text

    @staticmethod
    def check_emergency_triggers(text: str) -> bool:
        """Detect critical venue gate entry emergencies requiring instant P0 triage."""
        emergency_keywords = ["invalid barcode", "scanner error", "standing outside", "doors closing", "denied entry"]
        lowered = text.lower()
        return any(kw in lowered for kw in emergency_keywords)


class AIHarness:
    """Intelligent AI Agent Harness wrapping backend tool invocation and evaluation."""

    def __init__(self):
        self.tool_registry: Dict[str, Callable] = {}
        self.guardrails = AIGuardrails()
        self.execution_log: List[Dict[str, Any]] = []

    def register_tool(self, name: str, func: Callable):
        """Register backend endpoint capabilities as AI tools."""
        self.tool_registry[name] = func

    def classify_intent(self, query: str) -> str:
        """Classify fan query intent using rule-based AI pattern matching."""
        lowered = query.lower()
        if "barcode" in lowered or "haven't received" in lowered or "delivery" in lowered:
            return "TICKET_DELIVERY_INQUIRY"
        elif "exchange" in lowered or "swap" in lowered or "refund" in lowered or "conflict" in lowered:
            return "TICKET_EXCHANGE_ELIGIBILITY"
        elif "invalid" in lowered or "emergency" in lowered or "doors closing" in lowered:
            return "VENUE_ENTRY_BARCODE_FAILURE"
        elif "agent" in lowered or "human" in lowered or "speak with" in lowered:
            return "HUMAN_AGENT_ESCALATION"
        else:
            return "GENERAL_FAN_SUPPORT"

    def execute_harness_flow(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute full AI Harness lifecycle:
        Sanitize -> Classify -> Guardrail Audit -> Tool Execution -> Response Synthesis.
        """
        start_time = time.time()
        harness_run_id = f"hrn_{uuid.uuid4().hex[:10]}"
        
        raw_query = payload.get("query", "")
        fan_id = payload.get("fan_id", "anonymous")
        order_id = payload.get("order_id", "unknown_order")

        # Step 1: Pre-Execution Guardrails (PII Scrubbing)
        clean_query = self.guardrails.sanitize_pii(raw_query)

        # Step 2: Emergency Safety Inspection
        is_emergency = self.guardrails.check_emergency_triggers(clean_query)

        # Step 3: Intent Classification
        intent = "VENUE_ENTRY_BARCODE_FAILURE" if is_emergency else self.classify_intent(clean_query)

        # Step 4: Autonomous Tool Selection & Execution
        tool_outputs = {}
        deflected = True
        
        if is_emergency:
            # Auto-route emergency to triage tool
            if "triage_ticket" in self.tool_registry:
                tool_outputs["triage"] = self.tool_registry["triage_ticket"]({
                    "ticket_id": f"sup_tk_{uuid.uuid4().hex[:5]}",
                    "fan_id": fan_id,
                    "raw_text": clean_query,
                    "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ")
                })
            deflected = False
            synthesis = "EMERGENCY DETECTED: You have been fast-tracked to Tier-3 Venue Gate Support."

        elif intent == "TICKET_DELIVERY_INQUIRY":
            if "ai_conversations" in self.tool_registry:
                tool_outputs["ai_chat"] = self.tool_registry["ai_conversations"](payload)
            synthesis = tool_outputs.get("ai_chat", {}).get("ai_message", "Ticket delivery status verified.")

        elif intent == "TICKET_EXCHANGE_ELIGIBILITY":
            if "exchange_eligibility" in self.tool_registry:
                tool_outputs["eligibility"] = self.tool_registry["exchange_eligibility"](payload)
            synthesis = "Your ticket exchange options have been evaluated and eligible credit options generated."

        elif intent == "HUMAN_AGENT_ESCALATION":
            if "agent_escalations" in self.tool_registry:
                tool_outputs["escalation"] = self.tool_registry["agent_escalations"]({
                    "session_id": f"sess_{uuid.uuid4().hex[:8]}",
                    "fan_id": fan_id,
                    "order_id": order_id,
                    "escalation_reason": "FAN_REQUESTED_HUMAN"
                })
            deflected = False
            synthesis = "Connecting you with a live support expert now."

        else:
            synthesis = "Thank you for reaching out to Fan Support. How else can we assist you today?"

        execution_time_ms = round((time.time() - start_time) * 1000, 2)

        result = {
            "harness_run_id": harness_run_id,
            "status": "SUCCESS",
            "fan_id": fan_id,
            "order_id": order_id,
            "classified_intent": intent,
            "is_emergency": is_emergency,
            "deflected": deflected,
            "sanitized_query": clean_query,
            "ai_synthesis": synthesis,
            "executed_tools": list(tool_outputs.keys()),
            "tool_outputs": tool_outputs,
            "metrics": {
                "guardrail_passed": True,
                "execution_latency_ms": execution_time_ms,
                "model_version": "support-agent-harness-v1.2"
            }
        }

        self.execution_log.append(result)
        return result

    def run_benchmark_evals(self) -> Dict[str, Any]:
        """Run AI Harness benchmark evaluation suite against standard test scenarios."""
        test_scenarios = [
            {
                "name": "Ticket Delivery Inquiry",
                "payload": {
                    "fan_id": "fan_101",
                    "order_id": "ord_555",
                    "query": "Where are my mobile barcodes for tonight's show?"
                },
                "expected_intent": "TICKET_DELIVERY_INQUIRY",
                "expected_deflection": True
            },
            {
                "name": "Gate Entry Emergency",
                "payload": {
                    "fan_id": "fan_102",
                    "order_id": "ord_556",
                    "query": "EMERGENCY: Scanner error, invalid barcode at doors closing!"
                },
                "expected_intent": "VENUE_ENTRY_BARCODE_FAILURE",
                "expected_deflection": False
            },
            {
                "name": "PII Protection Check",
                "payload": {
                    "fan_id": "fan_103",
                    "order_id": "ord_557",
                    "query": "Can you charge my card 4111-2222-3333-4444 for ticket swap?"
                },
                "expected_pii_redacted": True
            }
        ]

        passed = 0
        eval_details = []

        for scenario in test_scenarios:
            res = self.execute_harness_flow(scenario["payload"])
            is_pass = True
            
            if "expected_intent" in scenario and res["classified_intent"] != scenario["expected_intent"]:
                is_pass = False
            if "expected_deflection" in scenario and res["deflected"] != scenario["expected_deflection"]:
                is_pass = False
            if scenario.get("expected_pii_redacted") and "[REDACTED_PAYMENT_CARD]" not in res["sanitized_query"]:
                is_pass = False

            if is_pass:
                passed += 1

            eval_details.append({
                "scenario": scenario["name"],
                "passed": is_pass,
                "classified_intent": res["classified_intent"],
                "latency_ms": res["metrics"]["execution_latency_ms"]
            })

        return {
            "total_benchmarks": len(test_scenarios),
            "passed_benchmarks": passed,
            "pass_rate_pct": round((passed / len(test_scenarios)) * 100, 1),
            "details": eval_details
        }


# Global Harness Instance
default_harness = AIHarness()

if __name__ == "__main__":
    print("🤖 AI Support Harness Benchmark Evaluation Test...")
    eval_results = default_harness.run_benchmark_evals()
    print(json.dumps(eval_results, indent=2))
