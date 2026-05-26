"""End-to-end test: give the agent a goal, watch it build a real form."""

from dotenv import load_dotenv
load_dotenv()

from agent.orchestrator import run_agent


GOAL = "Make a quick RSVP form for my sister's wedding on March 15th, including dietary preferences"

print(f"🎯 Goal: {GOAL}\n")
result = run_agent(GOAL)

print("=" * 60)
print("TRACE")
print("=" * 60)
for step in result["trace"]:
    if step["kind"] == "thought":
        print(f"\n💭 [turn {step['turn']}] {step['text'][:200]}")
    elif step["kind"] == "tool_call":
        print(f"\n🔧 [turn {step['turn']}] {step['name']}({step['input']})"[:300])
    elif step["kind"] == "tool_result":
        # Don't print full result — it can be long
        keys = list(step["result"].keys()) if isinstance(step["result"], dict) else "..."
        print(f"   ✓ returned: {keys}")

print("\n" + "=" * 60)
print("FINAL")
print("=" * 60)
print(result["final"])