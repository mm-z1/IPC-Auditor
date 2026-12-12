# Automated Identification of Dangerous IPC (Inter-Process Communication)

## Overview
A Python-based security auditing tool designed to statically and dynamically analyze Android APK files for exposed IPC components (Activities, Services, Receivers, Providers). This tool identifies vulnerabilities like Unauthorized Access, Data Leaks, and App Crashes (DoS).

## Architecture (4-Stage Pipeline)
1. Static Analyzer: Decompiles APK (apktool) and parses AndroidManifest.xml to find exposed components without permissions.
2. Intent Generator: Creates boundary test cases (Null inputs, oversized strings, malformed URIs).
3. Dynamic Runner: Executes ADB commands and monitors logcat for crashes or data leaks.
4. Reporter: Generates a clean JSON report and prints remediation advice.

## Usage

### 1. Requirements
- Python 3.x
- apktool
- adb (Android Debug Bridge)

### 2. Simulation Mode (No Emulator Required)
If you don't have an Android emulator connected, you can test the tool's logic using simulation:
python3 main.py --apk diva.apk --mode full --simulate

### 3. Real Live Testing (With Emulator)
To perform real-world testing, connect an Android emulator (e.g., MEmu, Genymotion) via ADB.
First, verify the device is connected:
adb devices

Then, run the tool without the --simulate flag:
python3 main.py --apk diva.apk --mode full

(Note: Make sure the target APK is installed on the emulator. You can install it via: adb install diva.apk)

## Output
- Console Summary: Colorful table with High/Medium severity levels.
- JSON Report: Detailed machine-readable report saved in reports/ folder.
- Exploit Notice: Advanced warnings for known data leaks (e.g., API Credentials).

## Remediation Advice
The tool automatically suggests fixes for detected vulnerabilities:
- Set android:exported="false" if external access is unnecessary.
- Enforce custom signature-level permissions.
- Validate and sanitize incoming Intent extras and URI data.

---
## 💻 Cross-Platform Support (Windows / Mac / Linux)
This tool works on all major operating systems. 

### For Windows Users:
1. Install Python 3.
2. Download `apktool.bat` and place it in your system PATH.
3. Install ADB and add it to Environment Variables.
4. Run: `python main.py --apk your_app.apk --mode full`

### For Mac Users:
1. Install Python 3 via Homebrew: `brew install python apktool android-platform-tools`
2. Run: `python3 main.py --apk your_app.apk --mode full`
