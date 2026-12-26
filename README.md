# Robrun ESP – Python starter

A Windows desktop starter with a separate transparent overlay, category toggles,
a screenshot-loading pipeline, and an adapter boundary for officially exposed
or explicitly permitted game data.

## Build a single Windows EXE
On a Windows 10/11 machine with Python 3 installed:
1. Extract this project.
2. Double-click `build_windows.bat`.
3. When the build finishes, find `dist\RobrunESP.exe`.

The executable is packaged with PyInstaller in one-file, windowed mode.
The first launch may take longer while the bundled files are unpacked.

## Run from source
```bash
py -m venv .venv
.venv\\Scripts\\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

## Current functionality
- PySide6 desktop dashboard
- Separate, transparent, always-on-top overlay
- Players, NPCs, Loot, Resources and Vehicles visibility switches
- Demo markers to verify overlay rendering
- Screenshot selection and OpenCV image loading
- Empty vision detection hook, ready for a Robrun-specific visual model
- Empty authorized data-provider hook

## Important limitations
The demo markers are placeholders, not live game detections. The current
screenshot pipeline loads and validates images but does not yet classify
Robrun entities. Recognition needs representative screenshots and labeled
examples. The data adapter intentionally does not inspect undocumented
process memory or bypass anti-cheat systems.

No compatibility with Easy Anti-Cheat is guaranteed. Do not run the overlay
with a protected game unless Robrun's rules explicitly permit it. This build
script packages the application; it does not hide it from anti-cheat software.


## Build automatically on GitHub (Windows runner)
1. Create a GitHub repository and upload the project files (including `.github/workflows/build-windows.yml`).
2. Open the repository's **Actions** tab.
3. Run **Build Windows EXE** (or push to `main`/`master`).
4. Open the completed workflow run and download the `RobrunESP-windows` artifact.

GitHub Actions performs the build on a real Windows runner. This workflow does
not hide the application from anti-cheat software or guarantee game compatibility.
