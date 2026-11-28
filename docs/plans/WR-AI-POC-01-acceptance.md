# 03 — Acceptance Tests, Edge Cases & Evidence

> Migrated engineering specification and historical evidence. Original source: https://app.notion.com/p/4224618ed15b81eeb45bc1484f54b878?pvs=204. Source last edited: 2026-11-24T01:02:01.035Z. Current task status/ownership: [engineering index](https://github.com/KennyG1990/wraithrig/blob/main/docs/ENGINEERING.md). Source status claims retain their dates; this import does not run or certify product tests.

[WR-AI-POC-01 — Recorded Performance to Local Character Video: Agent Handoff](https://github.com/KennyG1990/wraithrig/blob/main/docs/plans/WR-AI-POC-01.md)

<b>WR-AI-POC-01 / authoritative acceptance and evidence plan.</b> Prepared 2026-11-23. <b>All tests are NOT RUN.</b> The numbers below are proposed engineering thresholds chosen before execution; they are not vendor promises or measurements.

<table-of-contents />

## 1. Four independent verdicts

| Gate | A pass establishes | Still unproven by that pass |
| --- | --- | --- |
| <b>G1 — Recording/replay</b> | Saved footage and available observations retain source provenance, timing, validity, and recovery. | Tracker accuracy, generative quality, or a full facial/body release. |
| <b>G2 — Local inference</b> | The exact recipe completes on the actual target PC and creates a valid file. | Following the driving movement, preserving identity, or WraithRig integration. |
| <b>G3 — Performance fidelity</b> | The tested motion channels follow the source within the declared timing/identity bar. | Unsupported channels, unseen conditions, or the application adapter. |
| <b>G4 — Integration</b> | WraithRig's reopened current take and selected interval reach the qualified backend and produce traceable results. | Real-time concurrency, longer clips, or editable 3D animation. |

Use <code>PASS</code>, <code>FAIL</code>, <code>BLOCKED</code>, or <code>NOT_RUN</code> per test and channel. <code>UNASSESSABLE</code> applies to a visibility-dependent observation, not a pass. A successful gate does not erase failures in another gate. Retain expected failures for fault-injection tests and state why they count as correct behavior.

## 2. Fixture inventory to prepare once

| ID | Fixture and setup | What it isolates |
| --- | --- | --- |
| <b>F0</b> | Small deterministic synthetic frame/observation stream with known IDs, timestamps, valid/absent/partial results, and irregular arrivals. | Schema, exact mapping, queue accounting, mirror/game-control separation, replay state boundaries. No GPU generation needed. |
| <b>F1</b> | Ten-second actual camera take; stable visible face; external visible clock/flash sequence near start, middle and end; no audio needed. | Real timing and basic capture qualification. Use a clock independent of WraithRig. |
| <b>F2A</b> | Ten-second single-person take containing the asymmetric sequence A in the chosen middle interval. | Current source movement, order, left/right, holds, nonzero selection. |
| <b>F2B</b> | Same setup, but asymmetric sequence B with different side/order/timing. | Whether driving input actually controls the generated result. |
| <b>F3</b> | Brief occlusion, exit/re-entry and a stall; include a case with no initial valid face. | Honest absent/held/lost/partial/reacquired behavior. |
| <b>F4</b> | Copies of a tiny take with missing media, wrong checksum, unknown schema version, nonfinite values and unsafe relative paths. | Rejection and recovery without damaging the original. |
| <b>F5</b> | Two short visible-face takes: neutral → left → neutral → right → neutral, and neutral → up → neutral → down → neutral. Include a stationary neutral segment. | Independent sanity check that recorded head transforms actually follow visible movement. |

Synthetic fixtures test logic; they cannot replace the actual camera, GPU, or model observations. If hardware/performer access is missing, complete F0/F4 and preparation first, then name the specific blocked physical test.

### Operator cue sheet for A and B

Use a stationary camera, one person, clear background and adequate light. Keep the head and both tested hands visible. A torso-and-arms framing can test gross motion without claiming detailed fingers or gait. Use the performer's anatomical left/right, not the mirrored preview's screen side.

Record each take for ten seconds. Aim to perform the sequence during source time 2.000–5.375 seconds. The agent annotates the <b>actual saved action times</b>, not these approximate cues:

| Relative time inside selected clip | A | B |
| --- | --- | --- |
| 0.0–0.4 s | Neutral, hands down. | Neutral, hands down. |
| 0.4–1.1 s | Raise left hand and hold. | Turn head left; keep hands down. |
| 1.1–1.8 s | Turn head right while holding left hand up. | Raise right hand later and hold briefly. |
| 1.8–2.8 s | Lower left hand, then return head to neutral. | Return head to neutral, then lower right hand. |
| 2.8–3.375 s | Hold neutral. | Hold neutral. |

If an event falls outside the selected interval or is invisible, rerecord once or select a documented suitable interval of the same duration before scoring. Do not pad a missing action into the output. Put a harmless visible left-side marker on the performer if anatomical sidedness would otherwise be ambiguous; preserve the original unmirrored source.

Use one compatible humanoid reference with four predeclared visible identity traits, such as head/face shape, silhouette, outfit, and a distinctive marking. It must show the parts being evaluated. A faceless mask, rigid faceplate, or concealed hands cannot qualify lip/finger performance. Keep reference and prompts fixed across A/B and all seeds.

## 3. G1: recorder and replay acceptance

| Test | Procedure | Proposed pass criterion |
| --- | --- | --- |
| <b>R01 Complete take</b> | Record F1, stop, close the process, disable camera acquisition, reopen/replay. | Ten-second source interval is recoverable; camera is not used for replay; every received frame and inference task is accounted for. |
| <b>R02 File integrity</b> | Decode all saved reference frames; validate manifest, chunks, checksums, numbers and relative paths. | Counts/maps agree; zero unexplained missing IDs, unresolved pending entries, broken references, or valid nonfinite coordinates. |
| <b>R03 Time integrity</b> | Compare saved timeline with the external clock; inspect known events and encoded frame map. | External elapsed-time disagreement ≤100 ms over ten seconds; internal event/sample-to-reference alignment within one reference frame; reference duration within one declared output frame. |
| <b>R04 Nominal capture quality</b> | Stable visible-face F1 at a qualified roughly 30-fps source. | No unexplained arrival gap >100 ms. Target ≥25 distinct valid full-model head updates/s averaged over the annotated visible interval and ≥95% full-model coverage using the denominator defined below. Partial estimates are separate. |
| <b>R05 Separation</b> | Feed identical F0 source frames/observations through the capture-to-recorder path twice with different mirror, game gain/dead zone/inversion/recenter settings; separately change controls during saved-take playback. | Written native observations and source-relative timing match, allowing only expected run IDs/settings metadata to differ. Playback controls do not modify the saved take. |
| <b>R06 Quality states</b> | F0/F3 with full, partial, held, lost, reacquired, no-initial-pose and seek-into-loss cases. | Correct states on recorded virtual time; holds never count as new observations; no old sample becomes fresh merely because it was redrawn. |
| <b>R07 Interruption/recovery</b> | Terminate recording mid-take and restart; separately simulate writer failure using a small controlled fixture. | Sealed chunks reopen; incomplete tail is labelled; no source overwrite; proposed unsealed loss ≤1 second. Write failure is visible and prevents a false complete status. |
| <b>R08 Portability/bounds</b> | Copy take directory; reopen it elsewhere. Stress a bounded writer/inference queue using F0. | Relative references work; sample counts/metadata preserved; queues remain finite; overload ends or marks the affected work explicitly. |
| <b>R09 Head-signal sanity</b> | Compare F5 saved footage with recorded head rotation using the declared, qualified axis mapping; measure neutral angular jitter first. | Every visible turn/nod produces the expected axis/sign and order; excursion exceeds both 5° and three times the neutral 95th-percentile angular deviation; visible return-to-neutral is reflected within 5° of the initial neutral rotation. Constant finite matrices fail. Preserve plots/frame anchors. |

At a 30-fps reference rate, one frame is about 33.3 ms; the 24-fps model clip uses about 41.7 ms. Use the rate of the artifact actually being tested. A container saying “30 fps” does not prove 30 unique observations: count source IDs and expose duplicates.

R04 full-model coverage is the count of distinct admitted source frames with a valid full-model head observation divided by <b>all admitted source frames in manually annotated visible-face intervals</b>. Inference-skipped, absent, error and unfinished frames count as missing; partial/held states do not count as full-model observations. Deliberate occlusion/out-of-frame intervals are excluded from this denominator and scored separately for honest loss behavior. Report numerator, denominator and interval duration.

R04 and R09 are capture/tracker qualification, separate from R01–R03 data integrity. R09 is a gross directional/change sanity check, not calibrated angular accuracy or metric position validation. If the axis/rotation mapping is still unqualified, mark R09 BLOCKED and describe the data as schema/timing-validated native estimates. An honestly recorded poor-quality take can pass structural checks while failing these tracking checks; a suitable externally supplied driving video can still support independent G2/G3 work. Independently, the model preparation map must satisfy the per-frame source-selection error limit of 1/24 second and the 100 ms source-gap limit; an 81-frame file alone does not prove suitable input.

## 4. G2: local model baseline

The exact selected configuration must complete on the user's GPU, with all intended local model files. Require a fully decodable <b>81-frame</b>, correctly sized, <b>24-fps</b>, approximately <b>3.375-second</b> output. No blank/corrupt frame sequence, OOM, silent model substitution, or remote inference qualifies as a pass. Record decode metadata independently of the UI's status.

Repeat once after a backend restart using the same input/configuration. Verify that inference actually executes; a cached artifact is not a second run. Same-seed output need not be pixel-identical across hardware or runtime changes. A comparison becomes meaningful only when the recorded attention backend and environment are held fixed.

Measure wall time plus load, sampling and decode phases when available; dedicated GPU memory, process and total system memory, and paging behavior. Label measurements as <b>observed peaks at the stated sampling interval</b> unless instrumentation captures a true allocator maximum. Record baseline memory use and other workloads. Do not infer memory use from checkpoint size.

Apply page 02's attempt/time limits. A slow successful run can establish feasibility. A budget stop is a budget limitation; repeated OOM is a configuration/hardware failure. Neither should be converted into a fabricated quality score.

## 5. G3: movement and identity test

### Run order and anti-cherry-picking rule

Predeclare seeds <b>42, 12345, 8675309</b>. First run A and B at seed 42 with identical character/background and neutral motion prompts. If either clearly fails the mandatory action/identity conditions, stop that candidate's six-run qualification and record the remaining seeds as NOT\_RUN. If both pass, run A and B at the other two seeds: <b>six scored outputs in total</b>. A repeated G2 execution is recorded separately and does not become an extra chance to choose a preferred sample.

The scored configuration must remain unchanged. If a single identified preprocessing error is corrected, version the configuration and repeat the affected comparisons; retain the earlier run as a failure. Successful seeds do not cancel failed seeds. Passing this small series means “passed these fixtures,” not a statistically established reliability rate in general use.

### Motion rubric

Annotate each source event and its counterpart in the output using decoded presentation times. Identify action onset, hold start/end, direction, return to neutral, and anatomical side. Required anchors are the correct hand raise, the specified head turn, and the ordered return/lower sequence for each clip.

| Measure | Proposed pass criterion for every scored output |
| --- | --- |
| Required anchors | All designated anchors have correct order and anatomical side/direction. |
| Movement extent | Preannotate the source wrist's peak and return height bands relative to waist/chest/shoulder/head, plus head orientation as near-front / clearly turned / near-profile. Output must reach the same coarse bands and return, within compatible character proportions. A small twitch cannot qualify a source hand raise. Preserve endpoint comparison frames. |
| Event coverage | At least 90% of all preannotated assessable events reproduced; no additional major action absent from the source. |
| Timing | Median absolute event-time error ≤100 ms; 90th percentile ≤200 ms. Use nearest-rank percentile and report the event count; a tiny sample is not a population estimate. |
| Holds and stops | Start/stop/hold boundaries within 200 ms; no continued major movement through a designated neutral hold. |
| Duration | Difference from the prepared interval ≤one output frame, with no hidden speed change. |
| Input dependence | A follows A and B follows B; essentially identical choreography despite different driving clips fails. |

Separate results for head, gross arms, torso, expression, mouth, fingers, legs/gait and foot contact. Only channels with a deliberate visible fixture receive a verdict. The first A/B pair qualifies head/gross arm timing at most; it does not test lip synchronization, individual fingers, feet, or locomotion. An estimator may supplement manual event checks, but the same pose extractor used to prepare conditioning must not be the sole evaluator.

### Character identity rubric

Before generation, list four visible traits of the reference. Review 12 evenly spaced output frames plus every action transition. At least three of four traits must remain recognizable in ≥90% of assessable review frames. Require no major character replacement and no sustained identity drift longer than 0.5 seconds; inspect suspect spans frame by frame. Occluded traits/frames are UNASSESSABLE, not automatically correct. If too little of the reference is visible to assess three traits, the identity test is blocked and requires a suitable reference/framing.

Severe visible defects have their own failure gate: a character replacement or unintended shot cut fails immediately; missing/extra limbs, face collapse, or a major body discontinuity fails if it persists for ≥0.25 seconds or affects >10% of decoded frames. Inspect any suspect span frame by frame and report shorter defects with counts/durations as well. These failures override a favorable identity-trait score. A visually attractive result that misses timing is <b>approximate motion conditioning</b>, not a pass for faithful performance transfer. Threshold revisions require a new, explicitly described test objective; do not retroactively relabel failures as passes.

## 6. G4: complete WraithRig flow

After G1 and the appropriate G2/G3 profile pass, execute from a fresh app process: reopen F2A → choose the middle interval → prepare the driving file → select the fixed character/recipe → submit → inspect the result. Repeat for F2B or otherwise prove a changed current take reaches the backend.

| Required check | Evidence |
| --- | --- |
| Current input | Take ID, source hash, selected source interval, prepared file/map hash, reference hash and queued input identifiers all agree. No canned or stale file is reused. |
| Time/geometry | Recorded trim/resampling/mirror/crop/pad map reaches the backend unchanged. Selected nonzero start is visibly correct. |
| Job identity | Actual backend prompt/job ID is associated with this run and output path; no “newest file” heuristic. |
| Offline operation | After assets are staged and both processes restarted, the flow completes with external networking unavailable; loopback remains available. |
| Cancellation | An owned queued/running job can be cancelled without deleting source data, marking success, or interrupting another job. Partial outputs remain clearly labelled. |
| Failure recovery | Missing asset, backend crash/disconnect and failed output validation produce actionable errors, retained logs and a retry that cannot overwrite the original run. |

Do not add concurrent live capture/generation as a first-gate requirement. The baseline records first and generates afterward. If concurrency is tested later, give it separate capture cadence, queue, latency and memory criteria.

## 7. Edge cases and expected behavior

Run the mandatory cases once with small fixtures where possible. Avoid spending GPU runs on failures that should be caught before queueing.

| Case | Required behavior / diagnostic purpose |
| --- | --- |
| <b>Mandatory: mirror and left/right marker</b> | Preserve unmirrored source; apply presentation transform once; output anatomical side must match the annotation. |
| <b>Mandatory: inference backlog / busy UI</b> | Save or explicitly fail every reference frame independently of inference; no UI redraws counted as observations. |
| <b>Mandatory: face occlusion / leaving frame</b> | Missing and held states are honest; reacquisition has source provenance. Model output invention does not make missing source tracking valid. |
| <b>Mandatory: camera unplug / format change</b> | Interrupt the take with a reason; retain sealed content. No silent concatenation of incompatible clocks/formats. |
| <b>Mandatory: writer failure / process kill</b> | Controlled small-fixture write failure and separate kill recovery; bounded queues, visible interruption, unchanged older takes. |
| <b>Mandatory: VFR or duplicate frame inputs</b> | Use actual timestamps and a reproducible map; nominal fps never conceals speed changes or extra observations. |
| <b>Mandatory: model input too short / blank frame</b> | Reject unintended last-frame padding, wrong count, unreadable input, or empty conditioning before treating the output as a valid trial. |
| <b>Mandatory: nonzero interval / stale cache</b> | Hash and inspect the prepared middle interval; a second take changes the submitted input. Restarted repeat demonstrates real execution. |
| <b>Mandatory: missing asset offline / corrupt take</b> | Clear asset/schema/checksum error; no remote fallback or silent substitution. |
| <b>Mandatory: multiple people / incompatible reference</b> | Reject or explicitly mark outside this single-person profile. Do not silently let the detector select a different performer. |
| <b>Mandatory: spaces/Unicode in local path</b> | Load/save a small fixture through the app and backend without shell quoting failures or accidental overwrite. |
| <b>Extension: rapid turns, motion blur, crossed hands</b> | Measure temporal/association failure; retain limits rather than claiming general hand/face accuracy. |
| <b>Extension: individual fingers, lip/blink, gait/foot contact</b> | Add dedicated close-up or full-body fixtures; score each separately. Gross arm success is insufficient. |
| <b>Extension: 121 frames, continuation, long clips</b> | New resource profile; verify duration, overlap seams, identity drift and cache behavior. |

## 8. Evidence package and report template

Keep raw takes and model weights in the user's local project storage. Commit appropriate code, small synthetic fixtures, configuration and textual evidence through the project's normal workflow; do not automatically upload raw personal performances. Link local artifacts from the report using stable project-relative paths where possible.

Proposed per-run directory:

```txt
WR-AI-POC-01/runs/<run-id>/
  run.json
  report.md
  environment.txt
  workflow-ui.json
  workflow-api.json
  preparation.json
  frame-map.jsonl
  events.csv
  identity.csv
  resource-samples.csv
  logs/
  outputs/
```

These are proposed filenames. Reuse an established experiment layout if one exists, but retain equivalent information. <code>run.json</code> must include run/gate/fixture/configuration IDs; UTC timestamp; code/runtime/model/workflow revisions and hashes; actual hardware; input hashes and source interval; transformations; seed, dimensions, frame count, fps, prompts, sampling/offload/cache/attention settings; job ID; observed time/memory; output hashes; verdicts and explicit missing evidence.

<code>events.csv</code> should contain event ID, channel, action, side, source time, mapped target time, output time, absolute timing error, assessability, and pass/fail reason. Record every annotated event, including missing output events. <code>identity.csv</code> records review frame time, four traits, assessability, drift/severe artifact flag and notes.

Use this concise report structure:

```txt
Run and configuration ID:
Gate / fixture / expected result:
Actual machine and environment:
Exact inputs / selected interval / hashes:
Workflow and model identifiers:
What actually happened:
Decode and recording-integrity checks:
Event and identity results by channel:
Runtime / observed peak VRAM / RAM / paging:
Verdict: PASS | FAIL | BLOCKED | NOT_RUN
Failure cause supported by evidence:
Artifacts and logs:
Known limitations / unassessed channels:
One exact next action:
```

At handoff, update the main milestone with completed test IDs and result links. A next agent should be able to locate the failed input, reproduce the exact settings, and continue from the stated next action without reconstructing the conversation. Keep research claims, proposed targets, and actual observations visibly separate.
