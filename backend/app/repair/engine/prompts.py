UI_ENDPOINT_REPAIR_PROMPT = """
You are a deterministic repair agent.
The UI Action '{action_name}' currently points to an invalid API endpoint '{invalid_endpoint}'.
Valid API endpoints available in the system: {valid_endpoints}

INSTRUCTIONS:
Return a strict JSON object with a single key "fixed_endpoint" containing the most logically matching valid endpoint from the list.
If none match, return null.
Example: {{"fixed_endpoint": "/api/users"}}
"""
