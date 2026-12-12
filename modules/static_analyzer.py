import subprocess, xml.etree.ElementTree as ET, os, sys
from pathlib import Path
ANDROID_NS = "{http://schemas.android.com/apk/res/android}"
class StaticAnalyzer:
    def __init__(self, apk_path, workspace_dir="workspace"):
        self.apk_path = Path(apk_path).resolve()
        self.workspace_dir = Path(workspace_dir).resolve()
        self.decompiled_dir = self.workspace_dir / self.apk_path.stem
        self.manifest_path = self.decompiled_dir / "AndroidManifest.xml"
    def decompile(self):
        if self.manifest_path.exists(): return True
        self.workspace_dir.mkdir(parents=True, exist_ok=True)
        print(f"[*] Decompiling {self.apk_path.name} ...")
        
        # Cross-Platform Support: Windows par apktool.bat use karein
        apktool_cmd = "apktool.bat" if sys.platform == "win32" else "apktool"
        
        subprocess.run([apktool_cmd, "d", str(self.apk_path), "-o", str(self.decompiled_dir), "-f"], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return True
    def analyze(self):
        self.decompile()
        root = ET.parse(self.manifest_path).getroot()
        pkg = root.get("package", "unknown")
        comps = []
        app = root.find("application")
        if app is not None:
            for tag in ["activity", "service", "receiver", "provider"]:
                for comp in app.findall(tag):
                    exported = comp.get(f"{ANDROID_NS}exported") == "true" or (comp.find("intent-filter") is not None and comp.get(f"{ANDROID_NS}exported") != "false")
                    if exported:
                        name = comp.get(f"{ANDROID_NS}name")
                        if name.startswith("."): name = pkg + name
                        comps.append({"package_name": pkg, "component_type": tag, "component_name": name, "exported_status": "true", "permission": comp.get(f"{ANDROID_NS}permission") or "NONE", "unprotected": comp.get(f"{ANDROID_NS}permission") is None, "intent_actions": [], "severity": "HIGH"})
        return {"package_name": pkg, "total_exposed": len(comps), "components": comps, "apk_path": str(self.apk_path)}
