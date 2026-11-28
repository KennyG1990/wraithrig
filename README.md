# WraithRig — Offline Motion Studio

> **Engineering documentation:** [docs/ENGINEERING.md](docs/ENGINEERING.md) and [owning issues](https://github.com/KennyG1990/wraithrig/issues) are authoritative effective 2026-11-28T16:35:19-05:00 (America/Toronto). [Agent entry point](AGENTS.md). Notion is a maintained summary/reference; existing development and validation requirements continue.

WraithRig is a Windows prototype for seeing webcam motion and tracking quality. The current Capture Preview shows the Logitech C922 feed, face landmarks, head orientation, and separate frame counts for received video, processing, valid poses, and drops. It runs the face model locally.

## Windows installer

Run `dist/WraithRig-Setup-0.1.0-preview.exe` and open **WraithRig** from the Start menu. The Windows x64 preview bundles Python, the UI, the face model, and FFmpeg. [Build and test instructions](packaging/README.md) cover the local package. Its third-party assets still need a separate review before public distribution.

## Run the preview

The tested setup used Windows x64, a Logitech C922, Python 3.12.10, and an FFmpeg build with DirectShow support on PATH. The camera is selected by its Windows device name, `c922 Pro Stream Webcam`.

From the project folder in PowerShell, prepare the local Python packages and model once. These steps require internet access.

~~~powershell
$scratch = '.tmp\camera-fps'
New-Item -ItemType Directory -Force -Path $scratch | Out-Null
python -m pip install --no-cache-dir --only-binary=:all: --target "$scratch\site" -r requirements-preview.txt
if ($LASTEXITCODE -ne 0) { throw 'Could not install the preview packages.' }

$model = Join-Path $scratch 'face_landmarker.task'
curl.exe --fail --silent --show-error --location 'https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task' --output $model
if ($LASTEXITCODE -ne 0) { throw 'Could not download Face Landmarker.' }
if ((Get-FileHash -LiteralPath $model -Algorithm SHA256).Hash -ne '64184E229B263107BC2B804C6625DB1341FF2BB731874B0BCC2FE6544E0BC9FF') {
    throw 'Face Landmarker model hash did not match.'
}
~~~

Optional: add the public MediaPipe portrait fixture to use **Try sample**.

~~~powershell
curl.exe --fail --silent --show-error --location 'https://storage.googleapis.com/mediapipe-assets/portrait.jpg' --output '.tmp\camera-fps\portrait.jpg'
~~~

Open [Open Capture Preview.cmd](<Open Capture Preview.cmd>) and click **Start tracking**. The **Tracking** tab shows live status and the yaw curve without showing video. Switch to **Camera preview** to see the feed and landmark overlay without restarting tracking. In **Tracking**, choose a preset or adjust the curve, speed, dead zone, smoothing, and inversion. Click **Save profile** to keep the settings across restarts.

**Partial tracking** keeps the preview moving as long as enough original face points agree on a pose. **Points tracked** shows the match percentage and count during a loss, including when there is no usable pose. With **Landmarks** enabled, **Camera preview** shows current matches as green dots and unmatched points as red rings at their last confirmed positions. When support runs out, the preview holds the last pose briefly, then clears it. The Forza trial uses full detections for mouse movement.

For help with the frame counters, open **Settings → Performance**. **Settings → Windows Camera settings** opens Windows Settings. To change the C922's Low Light Compensation, stop tracking and open **Settings → C922 camera controls → Camera Control**. Starting tracking does not change the setting. Video remains in memory.

To diagnose tracking loss, enable **Settings → Record tracking losses**, wait for **Face tracked**, reproduce the loss, then **Stop tracking**. Use **Settings → Open tracking diagnostics** to open the saved session. The capture is off by default and saves local, unmirrored camera PNGs and JSON for evaluated failures, plus one last-good reference per episode. The JSON includes the observed model failure and per-point diagnostics whenever a reference exists. It records point IDs, the nearest mesh landmark indices, last confirmed positions and the tracking checks that failed. The source build stores these sessions under `.wraithrig/tracking-diagnostics`. The 0.1.0 installer predates this option.

**Forza Horizon 6 trial.** On the reference PC, start tracking and check **Forza output**. Park in Horizon Solo and use an in-car camera with Mouse Free Look enabled. Face forward and press **F8** to recenter, take the current yaw profile, and start hands-free look. Press **F8** again to stop. The helper releases Free Look when the game loses focus, tracking expires, or tracking stops. The trial is off by default and targets the verified local Steam executable. Local startup, toggle, and release checks passed. In-game camera behavior is still unverified.

## Qualification status

WP-01 is in progress. The C922 delivered 59.98 fps at 720p and 30.00 fps at 1080p with Low Light Compensation off in separate one-minute packet samples. The head probe processed every received frame in separate live runs. Valid pose detection occurred during only part of those longer runs. Fixture tests cover a 750 ms hold on the last valid head pose, expiration, and reacquisition. Owner review of the updated hold in a live turn and sustained visible-face coverage are open.

Setup 0.1.0 passed local offline layout and startup checks and predates the newest source features. Live game qualification, body and finger capture, full takes, and Blender handoff remain open. The [next milestone](docs/plans/2026-11-16-body-hands-and-walking.md) covers standing full-body tracking with fingers and gait-driven forward input in a selected game. See the [owning recovery issues](docs/ENGINEERING.md#authority-and-recovery) for current state, [historical test evidence](BACKLOG.md), and [product specification](docs/specification/01-product-charter.md) for the full release scope.

## Research

[Local AI Image & Video Generation — LoRA & RTX 5070 Feasibility](docs/research/2026-11-23-local-generative-media-feasibility.md) records the distinction between applications, models, and LoRAs; source-backed local image/video options; hardware limits; and a possible relationship to WraithRig's animation work. This is exploratory research, not implemented functionality or an approved change to the current release scope. [Matching Notion research page](https://app.notion.com/p/4224618ed15b818492f8d461e6d4c876?pvs=204).
