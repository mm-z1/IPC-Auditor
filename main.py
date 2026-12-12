import argparse, sys
from modules.static_analyzer import StaticAnalyzer
from modules.intent_generator import IntentGenerator
from modules.dynamic_runner import DynamicRunner
from modules.reporter import Reporter

GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
RESET = '\033[0m'

def simulate(tests):
    import random
    res = []
    for t in tests:
        o = random.choice(["CRASH", "SECURE", "NO CRASH"])
        if o == "CRASH":
            status = f"{RED}CRASHED (Vulnerable){RESET}"
            sev = "HIGH"
        elif o == "SECURE":
            status = f"{GREEN}SECURE (Access Denied){RESET}"
            sev = "PASS"
        else:
            status = f"{YELLOW}NO CRASH (Unauthorized){RESET}"
            sev = "MEDIUM"
        res.append({"component": t["component"], "test_name": t["test_name"], "status": status, "severity": sev})
    return res

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--apk", required=True)
    p.add_argument("--mode", default="full")
    p.add_argument("--simulate", action="store_true")
    a = p.parse_args()

    print("\n[STAGE 1] Running Static Analysis...")
    s = StaticAnalyzer(a.apk).analyze()
    
    # Yeh woh Static Analysis ka Detailed Summary hai jo aapko chahiye tha
    print("\n" + "="*70)
    print(f"  STATIC ANALYSIS SUMMARY — {s['package_name']}")
    print("="*70)
    print(f"  Exposed components found: {s['total_exposed']}\n")
    if not s["components"]:
        print("  [+] No exposed IPC components. App looks clean.")
    else:
        for c in s["components"]:
            perm = c["permission"]
            tag = "[UNPROTECTED]" if c["unprotected"] else f"[perm: {perm}]"
            print(f"  [{c['severity']}] {c['component_type']:<9} {c['component_name']}")
            print(f"           {tag}")
            if c["intent_actions"]:
                for act in c["intent_actions"]:
                    print(f"           action: {act}")
            print()
    print("="*70 + "\n")

    if s["total_exposed"] == 0: 
        sys.exit(0)

    print("\n[STAGE 2] Generating Test Cases...")
    i = IntentGenerator(s).generate_commands()

    print("\n[STAGE 3] Dynamic Execution...")
    d = simulate(i) if a.simulate else DynamicRunner(s["package_name"]).run_all(i)

    print("\n[STAGE 4] Generating Reports...")
    Reporter(s, d).generate_report()
