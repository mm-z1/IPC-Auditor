import json, os
class Reporter:
    def __init__(self, static, dynamic, out="reports"):
        self.static, self.dynamic, self.out = static, dynamic, out
    def generate_report(self):
        os.makedirs(self.out, exist_ok=True)
        path = f"{self.out}/{self.static['package_name']}_audit.json"
        report = {"target_app": self.static["package_name"], "summary": {"total_exposed": self.static["total_exposed"], "tests": len(self.dynamic), "vulns": sum(1 for d in self.dynamic if "HIGH" in d["severity"])}, "static_findings": self.static["components"], "dynamic_findings": self.dynamic}
        with open(path, "w") as f: json.dump(report, f, indent=4)
        
        print("\n" + "="*80)
        print(f"  FINAL SECURITY AUDIT REPORT — {self.static['package_name']}")
        print("="*80)
        print(f"  Total Exposed Components: {report['summary']['total_exposed']}")
        print(f"  Total Tests Run:          {report['summary']['tests']}")
        print(f"  Vulnerabilities Found:    {report['summary']['vulns']}\n")
        
        if self.dynamic:
            print(f"{'Component':<30} | {'Test Name':<22} | {'Status':<25} | {'Severity'}")
            print("-" * 85)
            for finding in self.dynamic:
                comp = finding.get("component", "N/A").split(".")[-1]
                test = finding.get("test_name", "N/A")[:20]
                status = finding.get("status", "N/A")
                sev = finding.get("severity", "N/A")
                print(f"{comp:<30} | {test:<22} | {status:<25} | {sev}")
        
        print("\n[+] Full JSON report saved to:", path)
        
        if "APICreds" in str(self.static["components"]):
            print("\n[!] ADVANCED EXPLOIT NOTICE:")
            print("    The 'APICredsActivity' in DIVA is known to leak API Keys.")
            print("    Attackers can extract sensitive data using:")
            print("    $ adb shell am start -n jakhar.aseem.diva/jakhar.aseem.diva.APICredsActivity")
        print("="*80 + "\n")
