class IntentGenerator:
    def __init__(self, report):
        self.pkg = report["package_name"]
        self.comps = report["components"]
    def generate_commands(self):
        tests = []
        for c in self.comps:
            cid = f"{self.pkg}/{c['component_name']}"
            t = c["component_type"]
            if t == "provider":
                tests.append({"component": c["component_name"], "type": t, "test_name": "Provider Content Query", "command": f"adb shell content query --uri content://{c['component_name']}", "expected_vuln": "Leak"})
                continue
            base = f"adb shell am start -n {cid}" if t == "activity" else f"adb shell am startservice -n {cid}" if t == "service" else f"adb shell am broadcast -n {cid}"
            tests.append({"component": c["component_name"], "type": t, "test_name": "Basic Invocation", "command": base, "expected_vuln": "Access"})
            tests.append({"component": c["component_name"], "type": t, "test_name": "Empty String Input", "command": f'{base} --es "k" ""', "expected_vuln": "NullPtr"})
            tests.append({"component": c["component_name"], "type": t, "test_name": "Oversized String", "command": f'{base} --es "k" "{"A"*2048}"', "expected_vuln": "Buffer"})
        return tests
