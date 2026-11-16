# Capture preview settings and pose hold

**Status** PARTIAL. Native settings and fixture state transitions passed. Live head turns in the revised preview await owner review.

Add a Settings menu with a Performance explanation, Windows Camera settings, and the C922 driver page when the primary Windows page does not expose Low Light Compensation. Listing or opening settings will not change the saved values. The driver page is user-controlled and requires the preview to be stopped.

Use the validated MediaPipe head transform as the observed pose. During loss, retain the entire last valid pose for up to 750 ms and explicitly label it held. Never apply a stale face overlay to newly captured images. After expiration, clear the assumed pose and show tracking loss. On reacquisition, display the new observed pose. The right-hand head orientation indicator makes the held pose observable. Pose coverage continues to count observations only.

Validation uses the normal Windows window and the stock fixture. Exercise observed → held → lost → reacquired, plus immediate loss before any pose is observed. Check the settings menu and dialog, and inspect the Windows camera and driver destinations on the actual host. Test around the project’s active preview without closing or changing it. Report native control proof separately from live head turns and game output.
