"""Use the register directly from Python (no MCP client needed)."""

from myai_policy.model import build_checklist, load_register

register = load_register()
checklist = build_checklist(register, profile="fintech", extra_triggers=["automated_decisions"])

print(f"Register as of {checklist['as_of']}")
print(f"Profile: {checklist['profile']} | Triggers: {', '.join(checklist['triggers'])}\n")
print("Required:")
for item in checklist["required"]:
    print(f"  - {item['title']} [{item['source']}]")
print("\nWatchlist (not law):")
for item in checklist["watchlist"]:
    print(f"  - {item['title']} ({item['status']})")
