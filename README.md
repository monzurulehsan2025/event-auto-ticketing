# Event Customer Support & Deflection Engine - Python MVP Backend

A lightweight, high-performance RESTful API backend built in Python to power **AI Fan Support**, **Self-Service Deflection**, **Intelligent Ticket Triage**, **Agent Workspace Escalations**, and **Real-Time Support Telemetry**.

---

## 1. Overview & Capabilities

This service provides an end-to-end fan support architecture for live event ticketing platforms:

1. **AI Support Agent Deflection**: Automatically answers fan inquiries regarding venue gate access, barcode issuance countdowns, and buyer guarantees to increase self-service rates.
2. **Self-Service Ticket Return & Exchange**: Evaluates policy eligibility for instant seat swaps, promo credits, and secondary marketplace resales.
3. **AI Support Triage & Urgent Routing**: Classifies customer sentiment and venue locality to auto-route critical P0 venue gate emergencies directly to Tier-3 support queues.
4. **Agent Workspace Handoff**: Packages fan transaction history, risk profiles, and 1-click fulfillment playbooks for human support experts.
5. **Real-Time Support Metrics**: Delivers telemetry on deflection percentages, CSAT scores, AI resolution speeds, and helpdesk health.
6. **AI Agent Harness & Guardrails**: Provides safety guardrails (PII masking, venue emergency fast-tracking), tool selection loops, and automated accuracy benchmarks.

---

## 2. Technical Architecture

- **Language**: Python 3
- **Framework**: Standard Python HTTP REST Server (`http.server`) & FastAPI-compatible API design.
- **AI Agent Harness**: Embedded harness layer (`ai_harness.py`) managing tool registries, PII scrubbing guardrails, intent classification, and benchmark evaluations.
- **Distributed Tracing**: Automatic `trace_id` (`trc_...`) & `span_id` (`spn_...`) generation, trace header propagation (`X-Trace-Id`), latency telemetry (`X-Response-Time-Ms`), and structured console logging.
- **Port**: Defaults to `8000` (`http://localhost:8000`).
- **Dependencies**: Standard Library only (Zero external package dependencies required).

---

## 3. How to Run & Test

### Start the Server
```bash
python3 main.py
# Server running at http://localhost:8000
```

### Run Unit Tests
```bash
python3 test_units.py
# Executes automated HTTP request/response validation across all 5 endpoints
```

---

## 4. RESTful API Endpoints & Specification

---

### Endpoint 1: AI Support Chat & Deflection
- **Method & Path**: `POST /api/v1/support/ai-conversations`
- **Description**: Receives a fan support query, classifies the intent, and returns an automated resolution with confidence metrics and actionable deep-links.

#### Request JSON
```json
{
  "fan_id": "fan_892341",
  "order_id": "ord_998124",
  "query": "My concert is tonight at MetLife Stadium and I still haven't received my mobile ticket barcodes on the app. Can I get a refund or instant transfer?",
  "channel": "mobile_app",
  "session_id": "sess_7718293"
}
```

#### Response JSON
```json
{
  "conversation_id": "conv_908123",
  "deflected": true,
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
}
```

---

### Endpoint 2: Self-Service Ticket Exchange Eligibility
- **Method & Path**: `POST /api/v1/self-service/ticket-exchange/eligibility`
- **Description**: Evaluates if a ticket order is eligible for automated self-service return, swap promo credit, or direct resale listing.

#### Request JSON
```json
{
  "fan_id": "fan_892341",
  "order_id": "ord_998124",
  "reason_code": "SCHEDULE_CONFLICT",
  "requested_action": "EXCHANGE_OR_SWAP"
}
```

#### Response JSON
```json
{
  "order_id": "ord_998124",
  "event_name": "Taylor Swift | The Eras Tour",
  "venue": "MetLife Stadium, East Rutherford, NJ",
  "event_date": "2026-08-15T19:00:00Z",
  "is_eligible": true,
  "eligible_options": [
    {
      "type": "SWAP_PROMO_CREDIT",
      "credit_amount_usd": 450.0,
      "bonus_percentage": 10,
      "total_promo_credit_usd": 495.0,
      "instant_processing": true
    },
    {
      "type": "DIRECT_RESALE_MARKETPLACE",
      "suggested_listing_price_usd": 480.0,
      "fee_waiver": true
    }
  ],
  "policy_notes": "Eligible under Flexible Fan Return policy up to 24 hours prior to door time."
}
```

---

### Endpoint 3: Support Ticket Intent & Venue Emergency Triage
- **Method & Path**: `POST /api/v1/ai/triage`
- **Description**: Analyzes fan message text, sentiment, and location metadata to route critical venue gate scanner issues to high-priority emergency queues.

#### Request JSON
```json
{
  "ticket_id": "sup_tk_40912",
  "fan_id": "fan_441029",
  "raw_text": "EMERGENCY: I am standing outside Madison Square Garden right now and the scanner says my ticket barcode is INVALID! The doors are closing in 15 minutes!",
  "event_id": "evt_msg_20260729",
  "timestamp": "2026-07-29T18:45:00Z"
}
```

#### Response JSON
```json
{
  "ticket_id": "sup_tk_40912",
  "primary_intent": "VENUE_ENTRY_BARCODE_FAILURE",
  "urgency": "CRITICAL_P0",
  "sentiment_score": -0.92,
  "is_at_venue": true,
  "recommended_routing": {
    "queue_id": "queue_venue_gate_emergency",
    "target_tier": "TIER_3_ON_CALL_RESOLVER",
    "sla_target_minutes": 3,
    "auto_escalated": true
  },
  "ai_summary": "Fan experiencing venue gate entry failure at Madison Square Garden due to barcode scanner error. Doors closing in 15 mins."
}
```

---

### Endpoint 4: Agent Tooling & Workspace Escalation
- **Method & Path**: `POST /api/v1/agent/escalations`
- **Description**: Handoffs an unresolved support interaction to a human support workspace with fan tier summary, chat history, and 1-click mitigation playbooks.

#### Request JSON
```json
{
  "session_id": "sess_7718293",
  "fan_id": "fan_892341",
  "order_id": "ord_998124",
  "escalation_reason": "AI_CONFIDENCE_BELOW_THRESHOLD",
  "transcript_snippet": [
    {
      "sender": "fan",
      "message": "The countdown timer finished but the barcode is showing error code 404."
    },
    {
      "sender": "ai_agent",
      "message": "Let me connect you with a live gate resolution specialist right away."
    }
  ]
}
```

#### Response JSON
```json
{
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
}
```

---

### Endpoint 5: Operational & Deflection Telemetry
- **Method & Path**: `GET /api/v1/support/metrics/summary`
- **Description**: Returns operational analytics on AI deflection rate, CSAT, contact volume breakdown, and backend system health.

#### Request JSON
*No Request Body required for `GET` requests.*

#### Response JSON
```json
{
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
    {
      "intent": "TICKET_DELIVERY_INQUIRY",
      "count": 4820,
      "deflection_success_pct": 91.2
    },
    {
      "intent": "PARKING_PASS_ACCESS",
      "count": 2310,
      "deflection_success_pct": 88.4
    },
    {
      "intent": "SEAT_ACCESSIBILITY_QUESTIONS",
      "count": 1450,
      "deflection_success_pct": 79.5
    }
  ],
  "system_health": {
    "ai_agent_uptime_pct": 99.98,
    "database_latency_ms": 12,
    "helpdesk_integration_status": "HEALTHY"
  }
}
```
