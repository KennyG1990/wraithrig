# 01 — Capture & Replay Contract

> Migrated engineering specification and historical evidence. Original source: https://app.notion.com/p/4224618ed15b8193b69cd2430db1b667?pvs=204. Source last edited: 2026-11-24T01:02:01.035Z. Current task status/ownership: [engineering index](https://github.com/KennyG1990/wraithrig/blob/main/docs/ENGINEERING.md). Source status claims retain their dates; this import does not run or certify product tests.

[WR-AI-POC-01 — Recorded Performance to Local Character Video: Agent Handoff](https://github.com/KennyG1990/wraithrig/blob/main/docs/plans/WR-AI-POC-01.md)

<b>WR-AI-POC-01 / G0–G1 implementation contract.</b> Prepared 2026-11-23. This page specifies proposed work and tests; it does not assert that recording or replay has been implemented.

<table-of-contents />

## 1. Reconcile the actual source first

The inspected GitHub main is <code>750c2dd2abbb906a37db2b47be5e0eda46a5d4d0</code>. The recent changes at that head are documentation; the published tracker remains a head-preview implementation. [WraithRig — Offline Motion Studio](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/PROJECT-CHARTER-SOURCE.md) describes a newer local Body & gait preview with body and hand work. Treat these as two different evidence states.

Before editing, capture <code>git status</code>, current branch/HEAD, relevant diffs, local instruction files, startup instructions, and the actual camera/tracker/recorder modules. Identify unpublished body/hand work and any existing complete recorder/replayer. Do not overwrite it or build a parallel duplicate based on the remote snapshot alone.

This first proof uses a <b>reference-video plus available-head-observations profile</b>. Include body/hands only if the local implementation supplies traceable observations. Missing expression, blink, lip, body, and finger channels remain explicitly unavailable. This is a slice of existing WP-03/WP-06/WP-07 work and Capture requirements, not completion of the full-channel release.

## 2. Verified published behavior and the correct seams

| Published implementation fact | Consequence for recording |
| --- | --- |
| Requested modes include 1280×720/60 and 1920×1080/30, but FFmpeg scales the pipe to <b>640×360 RGB24</b>. | Save requested format, negotiated format if observed, and actual stored dimensions separately. Unknown negotiation remains unknown. |
| <code>receive()</code> timestamps a completed raw frame using host monotonic time after reading it. Device PTS are not carried through the rawvideo pipe. | Label timestamp origin <code>host_decoded_frame_arrival</code>; never call it exposure time. |
| The inference queue is bounded to three frames and can skip frames when full. | Fan reference-media recording out <b>before</b> this queue; distinguish captured media from evaluated motion samples. |
| The preview retains only <code>latest</code>, and UI freshness is computed at display time. | Do not record from UI refresh or the displayed orientation widget. |
| The current <code>LossRecorder</code> saves evaluated failures and a prior good reference. | Preserve that feature; it is not the new complete-take writer. |
| Capture uses <code>-an</code>; head matrix handling does not provide facial expression coefficients. | The first take is silent. A visible mouth in footage does not establish a recorded lip-control channel. |

Sources: [capture\_preview.py](https://github.com/KennyG1990/wraithrig/blob/750c2dd2abbb906a37db2b47be5e0eda46a5d4d0/capture_preview.py), [tracking\_diagnostics.py](https://github.com/KennyG1990/wraithrig/blob/750c2dd2abbb906a37db2b47be5e0eda46a5d4d0/tracking_diagnostics.py), [partial\_face.py](https://github.com/KennyG1990/wraithrig/blob/750c2dd2abbb906a37db2b47be5e0eda46a5d4d0/partial_face.py).

Use one camera service. At reception, assign an immutable source-frame ID and timestamp, then give the bounded media writer ownership of the same unmirrored frame. After model and partial-head evaluation, append results keyed to that source ID. Save estimates before gameplay gain, dead zone, inversion, or recentering. Do not let encoding/disk work block the camera, model, or UI thread; a writer backlog must have an explicit failure policy.

Retaining 640×360 is acceptable for recorder qualification. It is a known limit on fine visual detail. Upscaling those pixels for a model does not create genuine facial/finger information. A later higher-resolution recording path is a separate change with new timing/resource tests.

## 3. Take format: extend the existing contract

Use [03 — Architecture & Data Contracts](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/03-architecture.md) as the canonical schema source. The following directory names and profile fields are proposed implementation choices, not a competing published schema.

```txt
take-<unique-id>/
  take.json
  source-frames/
  motion/
  events/
  reference/
  derived/
```

For this short proof, numbered source images plus sealed frame-group metadata are a simple recoverable media representation; build an MP4 after recording stops. A segmented video writer is also acceptable if its timing, decoding, and recovery are qualified. Do not make a monolithic, unfinished MP4 the only surviving source of the performance.

The manifest must contain:

| Group | Required meaning |
| --- | --- |
| Identity/status | Schema/profile version; unique take/session ID; UTC creation time; <code>in_progress</code>, <code>complete</code>, <code>interrupted</code>, or <code>recovered</code>. Structural status is separate from tracking quality. |
| Provenance | Actual application revision or source hashes; recorder/tracker versions; model filenames and hashes; immutable calibration/settings snapshot. |
| Source | Camera/source ID and epoch; requested mode; actual negotiation or null/unknown; saved size/pixel format; scale/crop/rotation; source unmirrored. |
| Clocks | Monotonic clock identity, origin label, take start/end, elapsed source time; original device timestamp null when unavailable. |
| Channels | Available/selected channel schemas and unsupported channels; native frame/units/scale status; observation methods. |
| Files | Relative paths, schema, chunk sequence, sealed status, counts, lengths, checksums. |
| Accounting | Received frames, saved frames, inference-submitted, queue-skipped, successful/absent/error results, and interrupted pending work. Do not collapse these into one frame count. |
| Derivations | Parent take/range; preparation recipe; output frame/time map; workflow/model/job IDs for generated media. |

Use the existing MotionFrame identity fields, including session, source, epoch and frame IDs. Serialize nanosecond timestamps losslessly as decimal strings; coordinates must be finite numbers or explicit nulls. Resolve schema changes before consumers use the files. A raw native matrix may live in a versioned extension while normalized semantic transforms remain unqualified.

## 4. Synchronization and accounting

For new records prefer <code>monotonic_ns()</code>. Start the take at the first accepted post-countdown frame, retain camera-session frame IDs, and keep times relative to that take's start. Track inference start/completion independently: an estimate belongs to the frame it analyzed, not the time the result finished.

Every frame received during the admitted recording interval must have either saved media or an explicit media-write failure. Every scheduled inference must resolve to an observation, absence, error, or interrupted status. Queue-skipped inference is explicit and does not imply the corresponding reference frame is absent. A long host-arrival interval does not reveal exactly how many sensor exposures were dropped; record the observed gap without inventing a hardware-drop count.

If body and hand tasks run at different rates, preserve their own source IDs and times. Do not attach an old hand result to a new body frame and describe them as simultaneous. Record the separately constructed increasing millisecond timestamp passed to MediaPipe, or a reproducible mapping to it; do not replace the original source clock with that API timestamp.

Camera reconnect, source-format change, sleep/resume, or a clock discontinuity interrupts this first short-take profile. Later multi-epoch continuation can be designed separately.

## 5. Exact reference/video preparation rule

A convenient constant-rate reference MP4 is a <b>derived</b> representation. Original frame times and motion observations remain unchanged. Store a map from each encoded frame and presentation timestamp back to the selected source frame/time. Duplicates are resampling choices, not additional camera observations.

For the initial model clip, use this deterministic proposed recipe:

1. Select the half-open source interval <code>[2.000, 5.375)</code> seconds from a valid ten-second take.
2. Produce 81 frames with output PTS <code>k / 24</code>, for <code>k = 0…80</code>; target source time is <code>2.000 + k / 24</code>.
3. Choose the nearest received frame within the selected interval; ties choose the earlier frame. Record its ID, time error, and whether it repeats the preceding selection. <b>For this nominal trial, every selected source frame must be within 1/24 second of its target time, and the selected source interval must contain no unexplained arrival gap over 100 ms.</b> If either proposed input-quality limit fails, choose another valid interval or block the nominal fidelity trial. A separately declared degraded-input experiment may retain the gap; silently repeating stale content cannot qualify this baseline. Do not interpolate missing motion samples.
4. Give each encoded frame duration <code>1 / 24</code> second, including the final frame. The last PTS is about 3.333 seconds; the clip's playback duration is 3.375 seconds.
5. Preserve aspect ratio with a declared fit-and-pad transform to the selected model dimensions. Record scaling/padding and mirror/rotation explicitly. Do not stretch anatomy, crop a tested limb out of frame, or mirror twice.
6. Create the silent driving file before opening it in the model workflow. Verify the actual decoded frame count, frame rate, duration, and dimensions; hash the file and its map.

The official model nodes can load/resize a whole input video before truncating their conditioning. Sending an entire long take and hoping <code>length=81</code> saves memory is therefore unsuitable. A 121-frame extension must create its own 5.042-second interval and mapping. See the exact workflow recipe in page 02.

For fidelity scoring, annotate events in the <b>saved source</b> and relate them through this map to prepared/output time. Intended cue times are not ground truth. Keep the reference MP4's visual transform distinct from the stored motion coordinate transform.

## 6. Honest head observations and playback

Preserve the source-frame model transform, partial estimate if any, method, anchor/support reference, and absent/error reason. A held pose references an earlier observation and its age; it is not a fresh measured transform. A lost interval has no current usable pose.

The published preview uses a 250 ms freshness window and a 750 ms hold. Partial optical-flow support can keep refreshing its support time; the two-second unsupported-reference expiry is not a two-second maximum lifetime for all partial tracking. Store the settings used and test boundaries against the actual local implementation.

Replay must compute observed/partial/held/lost using a <b>virtual clock on the recorded timeline</b>. Wall-clock time now must not make an old take permanently stale. Pause, seek, and slow playback must preserve sample provenance; advancing through an interval without new frames must still age a held sample into loss.

A valid raw estimate remains a valid estimate of its source frame even if inference/display was slow. Record observation existence separately from display freshness. Point-support percentages and RANSAC's algorithm confidence parameter are not probabilities of physical pose accuracy. [Published state and partial-fit implementation](https://github.com/KennyG1990/wraithrig/blob/750c2dd2abbb906a37db2b47be5e0eda46a5d4d0/partial_face.py)

## 7. Coordinates and controls

Keep the native finite 4×4 matrix separately. The published source uses relative depth and a virtual FOV in partial fitting; it does not demonstrate calibrated metric room position. Before producing the architecture's normalized <code>w,x,y,z</code> quaternion or metre-based translation, qualify axis signs, handedness, rotation mapping, units, and scale. Unknown native translation scale must stay labelled unknown/unqualified.

Display mirroring, gameplay recentering, response curves, inversion, and speed may change presentation/game output. They must change <b>zero recorded native samples for an identical input fixture</b>. A normalized adapter can be added only with explicit, versioned transforms and axis fixtures. G1 may preserve raw estimates without claiming that the complete canonical rig adapter exists.

## 8. Stop, finalize, and recover

Create unique take directories; never overwrite an earlier take. Write active tails with an in-progress suffix and seal roughly one-second chunks. Record file hashes/counts, finalize on the same filesystem, and publish the final manifest only after referenced files exist.

On Stop, cease admitting frames, drain bounded pending work, audit accounting, and then finalize. Encoder failure, writer saturation, disk-full/write-denied, or incomplete drain yields an interrupted take with a visible reason. Do not silently drop media and still claim complete status.

After process termination, validate sealed chunks and recover the readable prefix; identify incomplete tail and unresolved inference work. Proposed target: at most one second of unsealed material is lost. Test process-kill recovery; do not claim tested power-loss durability. Generation failures never alter the source take.

## 9. G1 exit checklist

The authoritative pass/fail matrix is page 03. Before leaving this stage, deliver the complete ten-second take, fresh-process camera-off replay, exact source/frame maps, external timing evidence, loss-state fixtures, checksum/schema validation, crash recovery, and a copied-directory reopen using relative paths. Report tracking availability separately from recording integrity. A sound video recorder can save a take with poor head estimates; that cannot be labelled qualified head tracking.
