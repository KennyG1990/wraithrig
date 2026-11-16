# Face orientation indicator

**Status** PARTIAL. Full lane. Source rendering verified in Windows Qt. Owner's live motion check remains open.

Replace the XYZ axes in the WraithRig source preview's Head orientation widget with a small face that shows yaw, pitch, and roll. Reuse `HeadOrientation.show_pose` and its existing pose matrix and state. The screenshot establishes the target widget. MediaPipe documents a right-handed camera space looking along negative Z. The rendered face uses that convention and screen-down Y. [MediaPipe face geometry](https://github.com/google-ai-edge/mediapipe/blob/master/docs/solutions/face_mesh.md)

The source folder has no Git checkout. The current renderer draws three projected axes when tracking and a dash while idle. Its callers are the sample action, camera lifecycle, and refresh loop. Repository and project vault searches found no existing face asset or orientation widget to reuse beyond this widget. No capability-map delta. Change the widget renderer only. Rollback restores that method and its imports. No webcam, game, stored configuration, installer, or network access is needed to validate.

Pass syntax checking and inspect the Windows Qt rendering at neutral, left and right yaw, pitch, roll, held and lost. Confirm the idle state discards the previous angle, translated or uniformly scaled poses preserve orientation, and the sample invokes the existing widget. Record fixture output here. The owner's live motion check remains separate.

## Close

The existing widget draws an original stylized face from the supplied rotation. Mint denotes tracking, amber denotes a held pose, and muted gray shows a neutral face when tracking is lost. Rendered all seven states in the Windows Qt source window and inspected the resulting [fixture image](../../.tmp/camera-fps/face-orientation-check.png). The Python syntax check, scale/translation invariance, and lost/reset check passed. **Try sample** acquired an observed pose through MediaPipe and updated this widget. Neither fixture opened a camera. Review confirmed that the renderer is the only executable change.

Owner check: Reopen **Open Capture Preview.cmd**, click **Start tracking**, then turn and tilt your head while watching **Head orientation**. Briefly leave tracking range to check the amber hold, then wait for the gray idle face.

Suggested commit title: Render a face in the head orientation widget.

## AAR

- Sustain: Render the actual widget in its containing Qt window and inspect yaw, pitch, roll, and loss together.
- Improve approach: Use distinct directional fixtures so a face drawing that fails to move cannot pass the visual check.
- Improve tools: Avoid requiring CIM access for a render-only check. The optional process query was denied, and the fixture's no-camera assertion covered the relevant boundary directly.
- Highest-risk evidenced weakness: No evidenced risk delta. Owner's live acceptance is pending.
