import subprocess, time, shlex
class DynamicRunner:
    def __init__(self, pkg): self.pkg = pkg
    def check_device_connected(self):
        r = subprocess.run(["adb", "devices"], capture_output=True, text=True)
        return len([l for l in r.stdout.strip().split("\n")[1:] if "device" in l]) > 0
    def run_all(self, tests):
        if not self.check_device_connected():
            print("[!] No device found.")
            return []
        res = []
        for t in tests:
            subprocess.run(["adb", "logcat", "-c"], capture_output=True)
            try:
                subprocess.run(shlex.split(t["command"]), capture_output=True, timeout=5)
                time.sleep(1.5) 
                
                log = subprocess.run(["adb", "logcat", "-d"], capture_output=True, text=True).stdout
                
                # 1. Check for Security Exception (Protected)
                if "SecurityException" in log and self.pkg in log: 
                    st, sev = "SECURE (Access Denied)", "PASS"
                
                # 2. Check for Crash (Vulnerability)
                elif "FATAL EXCEPTION" in log or "AndroidRuntime" in log:
                    st, sev = "CRASHED (High Risk)", "HIGH"
                
                # 3. Check if it was an Activity (Data Leak implies unauthorized access)
                elif t["type"] == "activity":
                    st, sev = "DATA LEAK (Unauthorized)", "HIGH"
                    
                else: 
                    st, sev = "NO CRASH (Unauthorized)", "MEDIUM"
            except subprocess.TimeoutExpired: 
                st, sev = "TIMEOUT (DoS)", "HIGH"
            except: 
                st, sev = "ERROR", "INFO"
            
            print(f"  [{sev}] {t['component'].split('.')[-1]:<20} -> {st}")
            res.append({"component": t["component"], "test_name": t["test_name"], "status": st, "severity": sev})
        return res
