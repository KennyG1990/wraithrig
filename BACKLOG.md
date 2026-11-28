# WraithRig backlog

> **SUPERSEDED AS CURRENT TRACKING — 2026-11-28T16:35:19-05:00 (America/Toronto).** Current ownership, status, acceptance and next actions are in the [engineering index and owning GitHub issues](docs/ENGINEERING.md). The material below is retained historical evidence. Its repository-missing claims and old Notion maintenance requirements are superseded; do not use them to infer today's code, claims or authorization.

## Historical record

## WP-01 — Qualification

**Status: PARTIAL (2026-11-15).** Both webcam modes delivered their nominal rates with Low Light Compensation off. The head probe processed every received frame. Design requirement — the initial live preview on his screen. Sustained valid face coverage, live review of the new pose hold, offline packaging, game, and rig qualification are open.

### Scope and evidence

First pass: inventory the current Windows PC and Blender installation, verify that the connected camera can stream, measure negotiated versus delivered camera modes, and identify the choices needed for the game and rig tests. Use the [WP-01 specification](https://app.notion.com/p/4184618ed15b814c8366f5e028bf3bd9) for the remaining release gates. The camera probe opens video locally and discards it without opening audio or saving footage. Camera sessions exit after their bounded run. No rollback of machine settings is needed.

Baseline: this workspace had no files, Git checkout, backlog, or handoff at inspection. Reused the installed FFmpeg, OpenCV, and Blender to inspect the host. No WraithRig runtime, take schema, rig map, or game adapter existed in this workspace. No project capability map or ADR was found in the WraithRig vault paths checked. No capability-map delta.

| Item | Observed |
| --- | --- |
| OS | Windows Home x64, 26H2, build 26300.9818 |
| CPU and memory | Ryzen 9 5900XT, 16 cores / 32 threads, approximately 32 GiB RAM available to the OS |
| GPU | GeForce RTX 5070, 12,227 MiB reported VRAM, NVIDIA driver 616.92 |
| Storage | 24.3 GiB free on C: and 1,202.3 GiB free on G: at inspection |
| Camera | Logitech C922 Pro Stream Webcam, Windows device started, Logitech driver 1.4.40.0 |
| Local tools | Blender 5.0.1, Python 3.12.10, OpenCV 4.13.0.90, PySide6 6.11.0, FFmpeg 9.0.2. MediaPipe absent from the checked Python environment. |

Evidence sources: Windows version and CPU registry properties, .NET available memory, PowerShell volume information, `nvidia-smi`, `pnputil /enum-devices /connected /class Image`, the active driver INF, `blender.exe --version`, and Python distribution metadata.

### Webcam results

`ffmpeg -list_options true -f dshow -i "video=c922 Pro Stream Webcam"` enumerated the named device and both MJPEG modes. FFmpeg then opened and decoded each mode to a null output. The independent packet probe used the command below and derived FPS from successive DirectShow packet timestamps after ignoring the first two seconds. It exited successfully for both modes with no nonpositive timestamp intervals.

~~~powershell
ffmpeg -hide_banner -nostdin -v error -f dshow -vcodec mjpeg -video_size 1920x1080 -framerate 30 -i "video=c922 Pro Stream Webcam" -map 0:v:0 -an -c:v copy -t 10 -f framecrc pipe:1
~~~

Repeat with `-video_size 1280x720 -framerate 60`. The command emits packet metadata to stdout. No video, audio, or frame checksums were retained.

| Negotiated MJPEG mode | Five-second decoded sample | Ten-second packet sample after warmup |
| --- | ---: | ---: |
| 1920×1080 at 30 fps | 18.85 fps | 15.00 fps (120 packets over 7.936 s) |
| 1280×720 at 60 fps | 14.82 fps | 14.84 fps (119 packets over 7.951 s) |

**[REPRODUCED]** The initial near-15 fps plateau occurred before decoding or inference. Windows reported auto-exposure enabled and Low Light Compensation on. Disabling only Low Light Compensation for the approved test recovered full camera delivery. Restoring it brought the 720p feed back to 14.83 fps. The original setting was read back on after both temporary tests. [Logitech C922 guidance](https://support.logi.com/hc/en-us/articles/360023345533-Maintain-a-constant-720p-60fps-stream-with-the-C922-webcam) · [Microsoft exposure priority](https://learn.microsoft.com/en-us/windows-hardware/drivers/stream/ksproperty-cameracontrol-auto-exposure-priority)

### Full-rate test and Capture Preview

| Mode, compensation off | Packet rate after warmup | Live probe processed / received | Frames with face pose |
| --- | ---: | ---: | ---: |
| 720p60 | 59.983 fps · 3,599 packets | 3,600 / 3,600 | 594 |
| 1080p30 | 30.000 fps · 1,800 packets | 1,800 / 1,800 | 564 |

Separate minute-long packet samples had consistent timestamps, no nonpositive intervals, and no gaps over two nominal periods. Separate minute-long live samples had zero queue drops or identical consecutive decoded images. The 720p live receiver reported 59.42 fps by host arrival time and 1080p reported 30.00 fps. Results establish delivery and throughput, with valid pose coverage unresolved in the absence of an independently controlled full-visibility run. A no-face frame yields no valid pose. The isolated Face Landmarker fixture processed 600/600 at 99.36 fps and rejected a blank input. The fixture is capacity evidence. The camera packet timestamps do not measure true exposure time or visible response.

Capture Preview opens locally from [Open Capture Preview.cmd](<Open Capture Preview.cmd>). It shows the C922 feed, face contours and landmarks, live frame rate, received/processed/pose counts, and application drops. The camera starts off and frames are kept in memory. Start and Stop passed in both modes in a Windows Qt window at the restored setting. The selected sample and mirror/landmark toggles were rendered and inspected. A missing camera showed an error and recovered controls. The app has been opened for maintainer. The remaining owner check is to click **Start camera**, turn his head while staying in frame, verify the overlay follows, switch **Landmarks** and **Mirror** to check the view, then click **Stop camera** and verify the image clears.

Design requirement — the initial live preview worked well at 15 fps and then explicitly instructed us to leave Low Light Compensation off. Set it off with auto exposure still on and read it back off after reopening the camera. The follow-up 720p60 head check processed 600/600 frames without queue drops at 59.41 fps by host arrival, including 538 consecutive valid transforms after acquisition over about nine seconds. Evidence is `.tmp/camera-fps/llc-off-permanent-720p60.json`. No reboot was part of the test.

The updated preview adds **Settings → Performance**, **Windows Camera settings**, and **C922 camera controls**. The native C922 **Camera Control** tab was opened on this PC and the Low Light Compensation box was visible and unchecked. Closed it without a write. The preview holds the complete last valid head pose up to 750 ms, shows it in amber, and displays tracking loss after expiration. Stale landmarks are cleared. The Windows Qt fixture passed initial absence, observed, held, expired, and reacquired states. A live turn past the detection boundary in the updated window remains to be checked .

Timing and count evidence is in `.tmp/camera-fps/llc-off-packets.json`, `llc-off-head-720p60.json`, `llc-off-head-1080p30.json`, `llc-restored-head-720p60.json`, and `live-preview-check.json` under the same scratch folder. The preview uses the installed FFmpeg and PySide6 with MediaPipe 0.10.32 and the pinned Google Face Landmarker task staged in that folder. Model SHA-256 is `64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff`.

### Open acceptance checks

- Camera and head: leave Low Light Compensation off . Finish a controlled seated run with the face continuously in view and steady light. In the updated app, turn until live pose is temporarily lost, verify the amber indicator stays steady briefly, then face forward to verify reacquisition. Track pose coverage and throughput separately. Measure capture quality separately for desk and standing framing.
- Game: maintainer selected Forza Horizon 6 for the first experiment. It is installed as Steam build 26422872. The preview includes an opt-in yaw-only mouse Free Look trial with **F8** to start, recenter, and stop hands-free look. Local tests passed for the toggle, target, cap, tracking loss, and release when the helper's input pipe closes. The parked Horizon Solo cockpit test and wheel/controller coexistence remain open. This is separate from formal opentrack acceptance. See [hands-free qualification](docs/plans/2026-11-15-forza-hands-free.md).
- Rig: receive the exact local rig file or an asset link, or confirm that a neutral licensed reference rig may be selected. Check usage rights, the armature and finger articulation, and facial controls for eyelids and jaw/lips. Use installed Blender 5.0.1 for qualification unless the first target requires a different version. A live import/reopen with those channels is later evidence.
- Runtime: the pinned face model loaded from bytes and handled a fixture and a blank input in the default sandbox. Verify all required local inference assets under network isolation and record dependency and asset licenses. Game, rig, export and offline packaging remain open.

### AAR

- Sustain: compare driver-declared formats with both decoded video and undecoded packet cadence.
- Improve approach: keep a labeled lighting condition and capture duration for repeat tests, and exclude startup before reporting delivered FPS.
- Improve tools: sandboxed CIM and camera binding failed while PnP and registry inventory worked. The scoped camera session outside the sandbox opened successfully. The first packet probe used an FFprobe option that it rejected. FFmpeg stream copy provided the needed packet evidence.
- Highest-risk observed weakness: near-15 fps supply leaves insufficient source frames for the proposed Play update target. Isolate lighting/exposure and compare capture paths before changing model or latency targets. Project lesson recorded here.
- Follow-up AAR: the on/off/on setting comparison isolated the frame-rate mechanism, and packet counts plus live frame accounting separated camera delivery from inference. Full visibility was not controlled during the sustained test, so report valid transforms separately. Media Foundation through the staged OpenCV build rejected the requested MJPEG option and did not provide a comparative rate. Native model and fixture path APIs rejected the Unicode project path, resolved by reading file bytes through Python. Camera access and upstream asset downloads needed scoped access. A Qt test using synchronous wait calls timed out; the normal Qt event loop passed both starts, stops, and the unavailable-device case. Highest remaining risk is interrupted pose coverage under intended desk lighting.
- Settings and hold AAR: keep general Windows Camera settings and the driver controls as separate links. Microsoft documents the former, and the real driver page exposed the required option. The sandbox blocked system URI launch until scoped access was used. In the driver UI, the accessible tab action failed to switch panes, while a screenshot-grounded click reached the correct pane. No camera setting was changed by the dialog test. The hold preserves a last measured pose without counting it as observed. Live turn and reacquisition quality remain open.

Tracking dashboard, 2026-11-16. **PARTIAL.** **Start tracking** now works on the default **Tracking** tab with camera imagery hidden. The Camera preview tab uses the same worker. The Tracker offers an editable yaw graph, presets, speed, dead zone, smoothing, inversion, and an explicit local save. **Forza output** exposes the existing arm switch. F8 snapshots the displayed settings and retains the existing bounded movement and release behavior. The Windows/native fixture passed tab transitions, curve mapping, profile persistence, and profile transport. Real game feel and controller coexistence remain open. See [tracking profile plan and AAR](docs/plans/2026-11-16-tracking-profile.md).

## Next WP-05 prototype and PLY-09 — Body, hands, and walking

**Status: SPECIFIED (2026-11-16).** Reuse the local camera worker for a standing body and finger preview. Qualify standing framing and model throughput, build a visible gait classifier, then prove release and activation in a local sink and the chosen game. Forza remains the existing head-look trial. The first walking title is open. [Plan and acceptance checks](docs/plans/2026-11-16-body-hands-and-walking.md)
