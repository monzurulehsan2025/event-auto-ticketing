#!/usr/bin/env python3
"""
Event Ticketing Customer Support MVP Backend with AI Harness
============================================================
Serves RESTful API endpoints for AI Support, Deflection, Triage, Agent Tooling, Operational Analytics,
and includes an AI Harness layer for agent tool execution, safety guardrails, and benchmark evaluation.
Supports standard Python execution (`python3 main.py`).
"""

import json
import sys
import time
import uuid
from datetime import datetime, timezone
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse

from ai_harness import default_harness

# Define hardcoded realistic datasets for Event Fan Support operations

DATASETS = {
    "ai_conversations": {
        "conversation_id": "conv_908123",
        "deflected": True,
        "intent": "TICKET_DELIVERY_INQUIRY",
        "confidence_score": 0.96,
        "ai_message": "Don't worry! Your tickets for 'Taylor Swift | The Eras Tour' at MetLife Stadium are guaranteed by our Buyer Protection Guarantee. The venue releases live mobile barcodes 4 hours prior to door time (4:00 PM EST). You can view the live countdown and refresh your ticket pass directly in your mobile app.",
        "suggested_actions": [
            {
                "action_type": "VIEW_BARCODE_COUNTDOWN",
                "label": "Open App Ticket Vault",
                "deep_link": "ticketapp://orders/ord_998124/vault"
            },
            {
                "action_type": "REQUEST_AGENT_ESCALATION",
                "label": "Speak with Gate Support Expert",
                "deep_link": "ticketapp://support/escalate?order_id=ord_998124"
            }
        ],
        "deflection_category": "AUTOMATED_INFO_DEFLECTION"
    },
    "exchange_eligibility": {
        "order_id": "ord_998124",
        "event_name": "Taylor Swift | The Eras Tour",
        "venue": "MetLife Stadium, East Rutherford, NJ",
        "event_date": "2026-08-15T19:00:00Z",
        "is_eligible": True,
        "eligible_options": [
            {
                "type": "SWAP_PROMO_CREDIT",
                "credit_amount_usd": 450.00,
                "bonus_percentage": 10,
                "total_promo_credit_usd": 495.00,
                "instant_processing": True
            },
            {
                "type": "DIRECT_RESALE_MARKETPLACE",
                "suggested_listing_price_usd": 480.00,
                "fee_waiver": True
            }
        ],
        "policy_notes": "Eligible under Flexible Fan Return policy up to 24 hours prior to door time."
    },
    "triage": {
        "ticket_id": "sup_tk_40912",
        "primary_intent": "VENUE_ENTRY_BARCODE_FAILURE",
        "urgency": "CRITICAL_P0",
        "sentiment_score": -0.92,
        "is_at_venue": True,
        "recommended_routing": {
            "queue_id": "queue_venue_gate_emergency",
            "target_tier": "TIER_3_ON_CALL_RESOLVER",
            "sla_target_minutes": 3,
            "auto_escalated": True
        },
        "ai_summary": "Fan experiencing venue gate entry failure at Madison Square Garden due to barcode scanner error. Doors closing in 15 mins."
    },
    "escalations": {
        "escalation_id": "esc_554109",
        "status": "ASSIGNED",
        "assigned_agent": {
            "agent_id": "ag_104",
            "name": "Sarah Jenkins",
            "team": "VIP & Gate Experience Support"
        },
        "fan_profile_summary": {
            "fan_id": "fan_892341",
            "tier": "VIP_PLATINUM",
            "lifetime_orders": 14,
            "risk_score": "LOW"
        },
        "suggested_playbooks": [
            {
                "playbook_id": "pb_reissue_barcode",
                "title": "Instant Barcode Re-generation (Fulfillment System Integration)",
                "one_click_action": "TRIGGER_FULFILLMENT_REISSUE"
            },
            {
                "playbook_id": "pb_issue_relocation_voucher",
                "title": "Issue Equivalent Seat Relocation Pass",
                "one_click_action": "RESERVE_COMP_SEAT"
            }
        ]
    },
    "metrics_summary": {
        "timeframe": "LAST_24_HOURS",
        "metrics": {
            "total_fan_contacts": 14850,
            "ai_deflected_contacts": 10692,
            "deflection_rate_pct": 72.0,
            "self_service_exchange_rate_pct": 18.5,
            "human_escalation_rate_pct": 9.5,
            "average_ai_resolution_time_seconds": 4.2,
            "average_human_handle_time_minutes": 6.1,
            "fan_csat_score": 4.85
        },
        "top_deflection_intents": [
            {"intent": "TICKET_DELIVERY_INQUIRY", "count": 4820, "deflection_success_pct": 91.2},
            {"intent": "PARKING_PASS_ACCESS", "count": 2310, "deflection_success_pct": 88.4},
            {"intent": "SEAT_ACCESSIBILITY_QUESTIONS", "count": 1450, "deflection_success_pct": 79.5}
        ],
        "system_health": {
            "ai_agent_uptime_pct": 99.98,
            "database_latency_ms": 12,
            "helpdesk_integration_status": "HEALTHY"
        }
    }
}

# Register tools with AI Harness
default_harness.register_tool("ai_conversations", lambda payload: dict(DATASETS["ai_conversations"]))
default_harness.register_tool("exchange_eligibility", lambda payload: dict(DATASETS["exchange_eligibility"]))
default_harness.register_tool("triage_ticket", lambda payload: dict(DATASETS["triage"]))
default_harness.register_tool("agent_escalations", lambda payload: dict(DATASETS["escalations"]))


class FanSupportRequestHandler(BaseHTTPRequestHandler):
    """HTTP Request Handler with Distributed Tracing & AI Harness Execution."""

    def _init_trace_context(self):
        """Extract or generate distributed trace_id and span_id."""
        self.start_time = time.time()
        incoming_trace = self.headers.get("X-Trace-Id") if hasattr(self, "headers") and self.headers else None
        self.trace_id = incoming_trace if incoming_trace else f"trc_{uuid.uuid4().hex[:12]}"
        self.span_id = f"spn_{uuid.uuid4().hex[:8]}"

    def _send_json_response(self, status_code: int, data: dict):
        if not hasattr(self, "trace_id"):
            self._init_trace_context()
            
        latency_ms = round((time.time() - self.start_time) * 1000, 2)
        timestamp_iso = datetime.now(timezone.utc).isoformat()
        
        payload = dict(data)
        payload["_trace"] = {
            "trace_id": self.trace_id,
            "span_id": self.span_id,
            "timestamp": timestamp_iso,
            "latency_ms": latency_ms
        }

        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Trace-Id, X-Span-Id")
        self.send_header("X-Trace-Id", self.trace_id)
        self.send_header("X-Span-Id", self.span_id)
        self.send_header("X-Response-Time-Ms", str(latency_ms))
        self.end_headers()

        response_body = json.dumps(payload, indent=2)
        self.wfile.write(response_body.encode("utf-8"))

        print(f"[{timestamp_iso}] [TRACE trace_id={self.trace_id} span_id={self.span_id}] "
              f"{self.command} {self.path} -> {status_code} ({latency_ms}ms)")

    def do_OPTIONS(self):
        self._init_trace_context()
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Trace-Id, X-Span-Id")
        self.send_header("X-Trace-Id", self.trace_id)
        self.send_header("X-Span-Id", self.span_id)
        self.end_headers()

    def do_GET(self):
        self._init_trace_context()
        parsed_path = urlparse(self.path).path

        if parsed_path == "/":
            self._send_json_response(200, {
                "service": "Event Customer Support Engine API & AI Harness",
                "status": "HEALTHY",
                "endpoints": [
                    "POST /api/v1/support/ai-conversations",
                    "POST /api/v1/self-service/ticket-exchange/eligibility",
                    "POST /api/v1/ai/triage",
                    "POST /api/v1/agent/escalations",
                    "GET  /api/v1/support/metrics/summary",
                    "POST /api/v1/ai/harness/execute",
                    "GET  /api/v1/ai/harness/benchmarks"
                ]
            })
        elif parsed_path == "/api/v1/support/metrics/summary":
            self._send_json_response(200, DATASETS["metrics_summary"])
        elif parsed_path == "/api/v1/ai/harness/benchmarks":
            eval_results = default_harness.run_benchmark_evals()
            self._send_json_response(200, eval_results)
        else:
            self._send_json_response(404, {"error": "Endpoint not found", "path": parsed_path})

    def do_POST(self):
        self._init_trace_context()
        parsed_path = urlparse(self.path).path
        content_length = int(self.headers.get("Content-Length", 0))

        request_body = {}
        if content_length > 0:
            raw_body = self.rfile.read(content_length).decode("utf-8")
            try:
                request_body = json.loads(raw_body)
            except json.JSONDecodeError:
                pass

        if parsed_path == "/api/v1/support/ai-conversations":
            resp = dict(DATASETS["ai_conversations"])
            if request_body.get("query"):
                resp["echo_received_query"] = request_body.get("query")
            self._send_json_response(200, resp)

        elif parsed_path == "/api/v1/self-service/ticket-exchange/eligibility":
            resp = dict(DATASETS["exchange_eligibility"])
            if request_body.get("order_id"):
                resp["order_id"] = request_body.get("order_id")
            self._send_json_response(200, resp)

        elif parsed_path == "/api/v1/ai/triage":
            resp = dict(DATASETS["triage"])
            if request_body.get("ticket_id"):
                resp["ticket_id"] = request_body.get("ticket_id")
            self._send_json_response(200, resp)

        elif parsed_path == "/api/v1/agent/escalations":
            resp = dict(DATASETS["escalations"])
            if request_body.get("session_id"):
                resp["session_id"] = request_body.get("session_id")
            self._send_json_response(200, resp)

        elif parsed_path == "/api/v1/ai/harness/execute":
            harness_result = default_harness.execute_harness_flow(request_body)
            self._send_json_response(200, harness_result)

        else:
            self._send_json_response(404, {"error": "Endpoint not found", "path": parsed_path})


def run_server(port: int = 8000):
    server_address = ("", port)
    httpd = HTTPServer(server_address, FanSupportRequestHandler)
    print(f"🚀 Event Customer Support Engine & AI Harness running at http://localhost:{port}/")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping Support Engine Backend.")
        httpd.server_close()


if __name__ == "__main__":
    port = 8000
    if len(sys.argv) > 1 and sys.argv[1].isdigit():
        port = int(sys.argv[1])
    run_server(port)
