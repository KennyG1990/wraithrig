# 02 — Models & Local Runtime Recipe

> Migrated engineering specification and historical evidence. Original source: https://app.notion.com/p/4224618ed15b814ba8fbc7b7fdd8c23f?pvs=204. Source last edited: 2026-11-24T01:02:01.035Z. Current task status/ownership: [engineering index](https://github.com/KennyG1990/wraithrig/blob/main/docs/ENGINEERING.md). Source status claims retain their dates; this import does not run or certify product tests.

[WR-AI-POC-01 — Recorded Performance to Local Character Video: Agent Handoff](https://github.com/KennyG1990/wraithrig/blob/main/docs/plans/WR-AI-POC-01.md)

<b>WR-AI-POC-01 / G2–G4 model recipe.</b> Research checked 2026-11-23. These are exact selected configurations to qualify locally. No model was installed or run on the user's PC during this documentation task.

<table-of-contents />

## 1. Selected models and the reasoning

Start with <b>Wan Animate 2 distilled INT8</b>. It accepts a character reference image and recorded RGB driving video through native ComfyUI nodes. WraithRig's head matrices, skeleton JSON, and a Blender rig are not required inputs to this path. [Official integration overview](https://blog.comfy.org/p/wan-animate-2-is-now-available-in) · [released model and workflow links](https://huggingface.co/Comfy-Org/Wan-Animate-2).

Use <b>Wan2.2-Animate-14B Q5\_K\_S GGUF with face-video conditioning</b> as the one fidelity fallback. Its explicit pose/face preparation offers a different conditioning path. It is not established as a lower-memory alternative. Defer VACE-1.3B, general text/image-to-video models, and custom character-LoRA training; none is needed to answer the first performance-transfer question.

### Evidence for trying a 12 GB machine

A workflow author reports the following single runs on an RTX 3060 12 GB, 32 GB RAM, ComfyUI 0.37.4 with SageAttention:

| Reported configuration | Size / frames | Peak VRAM | Peak RAM | Wall time |
| --- | --- | --- | --- | --- |
| Animate 2 distilled INT8 | 480×864 / 81 | 11.4 GB | 17.5 GB | 10m31s |
| Older Animate Q5\_K\_S GGUF | 480×864 / 81 | 11.7 GB | 24.6 GB | 7m05s |

These were author-workflow v1.0.0 results; the test OS was not stated. The GGUF relight LoRA did not load in that measured version and was fixed later. The current author workflow reportedly validates under ComfyUI 0.45.3 but was not GPU tested there. Our primary uses a different official graph and deliberate settings changes. These numbers support feasibility, not a runtime, memory, or quality promise for Windows/RTX 5070. [Pinned author report](https://github.com/Thefrizzy1/The_frizzy1-Workflows/blob/5015750786f35e920dc5352d19e606506ca583fa/workflows/wan2.2/animate-ultimate/README.md) · [changelog](https://github.com/Thefrizzy1/The_frizzy1-Workflows/blob/5015750786f35e920dc5352d19e606506ca583fa/workflows/wan2.2/animate-ultimate/changelog.md).

## 2. Runtime preparation

Use an isolated current official <b>ComfyUI Windows portable NVIDIA</b> installation, separate from WraithRig's Python environment. Current official documentation identifies the modern RTX package as CUDA 13.0 / Python 3.13 and starts it with <code>run_nvidia_gpu.bat</code>. Record the actual portable archive/version, ComfyUI core/frontend versions, embedded Python, PyTorch/CUDA runtime, NVIDIA driver, GPU identity, and free RAM/VRAM. Freeze that environment for the scored test series. [Official Windows portable instructions](https://docs.comfy.org/installation/comfyui_portable_windows).

Use the runtime's current Blackwell-compatible build rather than copying an older CUDA command from the original research repository. PyTorch's CUDA 13.0 guidance identifies Windows driver 580.88 as a minimum for that runtime lane; record the installed compatible driver rather than installing that exact historical version automatically. [PyTorch runtime guidance](https://pytorch.org/blog/pytorch-2-12-release-blog/).

SageAttention is an optional optimization. It was part of the author's measured environment, so the reported memory numbers may not reproduce without it. First verify the official GPU environment and graph. Only enable Sage when a build matches the actual Windows/Python/PyTorch/CUDA combination and startup logs confirm it loaded; record that as a separate runtime configuration. Do not turn compiling an attention kernel into a prerequisite for completing the recorder. [SageAttention upstream](https://github.com/thu-ml/SageAttention).

Planning allowance: roughly 25 GB of primary weights, about 17 GB of additional fallback assets, plus the runtime, download cache, source footage, and outputs. Use <b>80 GB free disk as proposed setup headroom for both lanes</b>, not a measured minimum requirement. Check current disks; the project's old free-space inventory is historical. Acquire the primary first and fallback assets only if needed. Downloads/setup may use the network; test inference again with external network access unavailable after assets are present.

Record SHA-256 for every downloaded file, its source URL/revision, size, and license identifier. The listed model cards identify Apache-2.0 for the primary and GGUF model; preserve actual notices with the acquired assets. File size is not the amount of VRAM needed. Offloading, activations, cache, and the encoder affect runtime memory.

## 3. Primary assets: exact filenames

Paths below are relative to <code>ComfyUI/models/</code>. Obtain all four files from the linked Comfy-Org repack; retain their exact names.

| Folder | Asset |
| --- | --- |
| <code>diffusion_models/</code> | [wan\_animate\_2\_distill\_int8\_convrot.safetensors](https://huggingface.co/Comfy-Org/Wan-Animate-2/resolve/main/diffusion_models/wan_animate_2_distill_int8_convrot.safetensors) |
| <code>text_encoders/</code> | [umt5\_xxl\_fp8\_e4m3fn\_scaled.safetensors](https://huggingface.co/Comfy-Org/Wan-Animate-2/resolve/main/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors) |
| <code>clip_vision/</code> | [clip\_vision\_h.safetensors](https://huggingface.co/Comfy-Org/Wan-Animate-2/resolve/main/clip_vision/clip_vision_h.safetensors) |
| <code>vae/</code> | [Wan2\_1\_VAE\_bf16.safetensors](https://huggingface.co/Comfy-Org/Wan-Animate-2/resolve/main/vae/Wan2_1_VAE_bf16.safetensors) |

Source of filenames/folders: [official model card](https://huggingface.co/Comfy-Org/Wan-Animate-2). The primary graph requires no custom personalization or acceleration LoRA.

## 4. Primary workflow: pinned source and exact changes

Use [video\_wan\_animate2\_distilled.json at the inspected commit](https://github.com/Comfy-Org/workflow_templates/blob/cf1048587a3a416d924dc2851701f1fde96978ca/templates/video_wan_animate2_distilled.json).

- Repository commit: <code>cf1048587a3a416d924dc2851701f1fde96978ca</code>.
- Git blob ID: <code>2babb658e9ed7d360239a226452292347d50ce3d</code> (this is not a SHA-256 weight checksum).
- Use the <b>distilled</b> file. The adjacent non-distilled template uses a different base-model/LoRA recipe.
- Some embedded notes are stale. The inspected graph and settings below define this trial; do not combine them with old six-step base-model instructions.

Import the JSON into the current frontend. Resolve model selectors to the four exact files. This native graph avoids the alternate workflow's mixed GGUF dependencies. Set:

| Setting | Baseline value / action |
| --- | --- |
| Active generation | Node <b>261</b>, first chunk. |
| Output dimensions | Choose once at G0 and retain throughout G2–G4: default <b>864×480 landscape</b> for WraithRig's published landscape input, or <b>480×864 portrait</b> if the actual source warrants it. Both are deliberate changes from the template's 482×854. A later canvas change requires two G2 executions for that new profile. |
| Length | <b>81 frames</b>, with an already-prepared 81-frame driving file. |
| FPS | Prepare the input at <b>24 fps</b>. The graph inherits input FPS. |
| Seed | <b>42</b>, fixed, then the predeclared evaluation seeds. Verify the actual queued seed. |
| Sampling | <b>10 steps</b>, <code>simple</code> scheduler, <code>lcm</code> sampler, CFG <b>1</b>, denoise <b>1</b>, sampling shift <b>5</b>. |
| Cache | Change <code>cache_device</code> from <b>gpu</b> to <b>cpu</b>; keep <code>cache_dtype=int8</code>. |
| Context windows | <code>false</code>. This setting does not disable the cache. |
| Conditioning | Reference strength <b>1</b>, pose strength <b>1</b>, pose start <b>0</b>, pose end <b>1</b>. |
| First chunk | Frame offset <b>0</b>; continue-motion input unconnected; trim-duplicated-frame <b>false</b>. |
| Continuation | Leave node <b>603</b> bypassed (<code>mode=4</code>) and its outputs unconnected; node <b>289</b> second-image input stays unconnected. |
| Character prompt | Edit external text node <b>605</b>, which overrides linked text fields inside node 261. Describe only the reference character and simple setting. |
| Motion prompt | Edit external text node <b>604</b> to the same neutral text for both clips: <code>A single person moves naturally.</code> Do not list the test actions. |
| Negative prompt | Keep the pinned graph's default for the initial series; preserve its exact text in the exported recipe. |

Verified internal nodes: <code>BasicScheduler</code> 18 holds ten steps; sampler selector 27 is <code>lcm</code>; sampler 19 has CFG 1; sampling node 95 has shift 5. If seed/length are not exposed clearly by the frontend, inspect the subgraph and verify them in the exported API graph before submitting.

Output route: node 261's <b>image output, slot 2</b>, enters batch node 289, then <code>CreateVideo</code> 245, then <code>SaveVideo</code> 246. Node 245 obtains FPS through <code>GetVideoComponents</code> 288; its visible <code>30</code> widget is overridden. The input's audio is also connected, so use a silent prepared clip for this milestone. Use a unique output prefix per run. The side-by-side branch is for inspection, not the authoritative generated-file metadata.

Pre-fit and pad both image/video inputs to the chosen canvas. Inspect previews inside the graph because its resize/crop operations can otherwise remove limbs or distort the intended framing. Record all transformations. Do not assume matching nominal dimensions proves the body survived preprocessing.

The native implementation accepts lengths <code>4n+1</code>; it truncates excess conditioning frames and repeats the last frame when input is too short. The graph can decode/resize frames before that limit. Therefore pretrim, verify the prepared input really has 81 frames, and reject unintended padding. A 121-frame extension is schema-valid, but its memory use has not been qualified. [Native Wan node implementation](https://github.com/Comfy-Org/ComfyUI/blob/master/comfy_extras/nodes_wan.py), inspected blob <code>02ec00ad3b10d64937518d57df19e29a47844445</code>.

Export both the human-editable UI workflow and its <b>API-format</b> prompt after configuration. Save hashes of both. Do not send the UI JSON directly to <code>/prompt</code>; the executing graph uses node <code>class_type</code> and input mappings. Validate against the installed node definitions and record any conversion errors. No custom node installation should be necessary for the primary native graph.

## 5. G2 baseline procedure

Use the exact published demo pair from the pinned template repository: [drive\_doll\_street\_dance.mp4](https://raw.githubusercontent.com/Comfy-Org/workflow_templates/cf1048587a3a416d924dc2851701f1fde96978ca/input/drive_doll_street_dance.mp4) and [ref\_doll\_realistic.png](https://raw.githubusercontent.com/Comfy-Org/workflow_templates/cf1048587a3a416d924dc2851701f1fde96978ca/input/ref_doll_realistic.png). Both files' existence was verified; their contents were not decoded during this research. The video is listed as 660,559 bytes with Git blob <code>f10288ce6e96ed0fe46dfde71977d35a72a36a51</code>; the image is 1,457,347 bytes with Git blob <code>8a248143f124c04d50d35c22a520f21f17fdc0e8</code>. Compute SHA-256 after acquisition, inspect the original FPS/count/framing, normalize to the required 81-frame/24-fps fixture, and select the prepared video in <b>LoadVideo 240</b> and reference in <b>LoadImage 189</b>. If acquisition is unavailable, use a supplied/local consented single-person fixture and record the substitution; the controlled A/B fixtures in page 03 can also establish G2.

Prepare 81 frames at 24 fps, inspect all frame-count/framing requirements, and close WraithRig capture and other GPU workloads. Start the primary configuration, record a cold execution, decode the result independently, and collect the resource/time logs. Restart the backend and repeat the same configuration/input once. This prevents an execution-cache hit from being mistaken for a second inference.

Proposed investigation budgets: <b>45 minutes per attempt; three hours per candidate for the initial scored evaluation</b>. These are bounded work budgets, not promised render times or product requirements. A budget stop is <code>BLOCKED</code> with <code>reason=budget</code>, not proof the model cannot run. Preserve progress and measured throughput so a later extension can be chosen rationally.

## 6. Fidelity fallback recipe

Use [The\_frizzy1\_wan-animate-ultimate\_v2.0.1.json at the inspected commit](https://github.com/Thefrizzy1/The_frizzy1-Workflows/blob/5015750786f35e920dc5352d19e606506ca583fa/workflows/wan2.2/animate-ultimate/The_frizzy1_wan-animate-ultimate_v2.0.1.json).

Git blob ID: <code>db48774c5de52913b7f8b7e34f0d7a172a84ed2d</code>. This unified graph contains both model branches. Missing node classes and connected model selectors can cause validation failures even when the intended branch is elsewhere; do not assume an unselected branch removes all dependencies. Primary assets already acquired above may still be required by its exported graph. [Validation implementation](https://github.com/Comfy-Org/ComfyUI/blob/master/execution.py).

Install <b>city96/ComfyUI-GGUF</b> in this isolated portable environment only when using the fallback. The maintainer's portable commands, run from the portable root, are:

```shell
git clone https://github.com/city96/ComfyUI-GGUF ComfyUI/custom_nodes/ComfyUI-GGUF
.\python_embeded\python.exe -s -m pip install -r .\ComfyUI\custom_nodes\ComfyUI-GGUF\requirements.txt
```

Record its installed commit/dependency versions and restart ComfyUI. If the directory exists, inspect it rather than cloning over it. [Maintainer installation instructions](https://github.com/city96/ComfyUI-GGUF).

Additional assets, relative to <code>ComfyUI/models/</code>:

| Folder | Asset |
| --- | --- |
| <code>diffusion_models/</code> | [Wan2.2-Animate-14B-Q5\_K\_S.gguf](https://huggingface.co/QuantStack/Wan2.2-Animate-14B-GGUF/resolve/main/Wan2.2-Animate-14B-Q5_K_S.gguf) |
| <code>loras/</code> | [lightx2v\_I2V\_14B\_480p\_cfg\_step\_distill\_rank64\_bf16.safetensors](https://huggingface.co/Comfy-Org/Wan-Animate-2/resolve/main/loras/lightx2v_I2V_14B_480p_cfg_step_distill_rank64_bf16.safetensors) |
| <code>loras/</code> | [wan2.2\_animate\_14B\_relight\_lora\_bf16.safetensors](https://huggingface.co/Comfy-Org/Wan_2.2_ComfyUI_Repackaged/resolve/main/split_files/loras/wan2.2_animate_14B_relight_lora_bf16.safetensors) |
| <code>vae/</code> | [wan\_2.1\_vae.safetensors](https://huggingface.co/Comfy-Org/Wan_2.2_ComfyUI_Repackaged/resolve/main/split_files/vae/wan_2.1_vae.safetensors) |
| <code>checkpoints/</code> | [sdpose\_wholebody\_fp16.safetensors](https://huggingface.co/Comfy-Org/SDPose/resolve/main/checkpoints/sdpose_wholebody_fp16.safetensors) |
| <code>diffusion_models/</code> | [rt\_detr\_v4-x-hgnet\_fp16.safetensors](https://huggingface.co/Comfy-Org/SDPose/resolve/main/diffusion_models/rt_detr_v4-x-hgnet_fp16.safetensors) |

These locations follow the [inspected workflow asset list](https://github.com/Thefrizzy1/The_frizzy1-Workflows/blob/5015750786f35e920dc5352d19e606506ca583fa/workflows/wan2.2/animate-ultimate/downloads.md). The GGUF maintainer also documents <code>models/unet/</code>; if the exact file does not appear in the loader, correct its registered path using that convention rather than downloading another copy. Reuse the primary text encoder and CLIP vision file.

Select <code>Wan 2.2 Animate GGUF (best lip-sync, low VRAM)</code> in the workflow's model dropdown; this is the author's label, not a validated performance claim. Select Q5\_K\_S, enable <b>Face video</b>, and use the same prepared 81-frame/24-fps input, reference, neutral prompts, and seed series. Explicitly set the fallback's <b>width/height to the chosen G0 canvas and length to 81</b>; verify these in its queued API graph instead of assuming the input file controls output settings. Keep <b>four steps, CFG 1, Euler, simple scheduler, shift 6</b>, and both supplied LoRA strengths at <b>1</b>. Do not substitute Q8\_0 on the assumption it is equally feasible.

This branch detects the person with RT-DETR, extracts SDPose wholebody features, draws conditioning poses, and crops face video to 512×512. Inspect and save the prepared pose/face previews: missing joints, wrong subject, or an empty face crop is an input failure. The fallback's output is explicitly <b>24 fps</b>, so a 30-fps input would change timing if left untreated. The <code>face_video</code> switch affects this fallback, not primary Animate 2.

## 7. Bounded failure decisions

| Observed failure | Next action |
| --- | --- |
| Missing file/node, incompatible runtime, failed GPU detection | Fix the identified environment/path error once and record it. Do not change model selection to disguise a setup failure. |
| OOM on the primary | Verify CPU/INT8 cache, exact INT8 model, pretrimmed input, and no concurrent GPU job. Restart once after correcting a discovered configuration error. If the intended configuration still fails, try <b>49 frames at the same dimensions</b> as one separately labelled memory-reduction trial: prepare a new 49-frame/24-fps input and map lasting about 2.042 seconds, then set model length to 49. This cannot pass the 81-frame milestone. |
| Two reproducible failures of an unchanged intended configuration | Stop repeating it. Preserve both logs and mark that configuration blocked. Do not endlessly vary flags. |
| Successful file, wrong movement/identity | Apply the G3 scoring. If the primary fails, evaluate the specified GGUF fallback; keep the failed primary samples. |
| Primary OOM and no quality result | Do not present GGUF as a guaranteed memory cure. Its measured RAM use was higher. A separately budgeted fallback feasibility attempt is allowed, with that limitation recorded. |
| Both candidates fail fidelity | Report approximate conditioning or unsupported channels as observed. Do not start custom training, change thresholds after viewing results, or substitute generic image-to-video and call the problem solved. |
| Need more duration | Only after the baseline passes, test 121 frames as a new profile. Continuation seams and long clips remain outside the first milestone. |

## 8. Minimal local adapter after the model passes

The adapter contract is: selected take/range + character image + recipe ID → prepared input files/map → one local job → output artifacts and a manifest. The worker reads immutable inputs and writes a new run directory. Reject missing/corrupt assets and unsupported schemas before queueing expensive work.

Use a dedicated local ComfyUI process bound to loopback. Stage copies of the prepared files under the owned backend's loader-visible input root, for example <code>ComfyUI/input/wraithrig/<run-id>/driver.mp4</code> and <code>reference.png</code> after a recorded PNG preparation step. The loader values are the relative names <code>wraithrig/<run-id>/driver.mp4</code> and <code>wraithrig/<run-id>/reference.png</code>, not arbitrary absolute take paths. Verify the staged file hashes equal the preparation manifest and that the installed loaders accept those entries before submission. Never move or edit the original take to satisfy a loader.

Export an API-format workflow from the working graph; substitute only defined staged input names, prompts, seed, size and length. Validate node types via <code>/object_info</code>, submit using <code>/prompt</code>, retain the returned <code>prompt_id</code>, and query that job's <code>/history/{prompt_id}</code>. Resolve the SaveVideo file entries from that job's history within the owned backend output root, reject path escapes/type mismatches, independently decode and hash the actual file, and copy/reference it in this run's artifact directory. Do not identify results by the newest file in a shared output folder. [Official server routes](https://docs.comfy.org/development/comfyui-server/comms_routes).

Cancellation must target owned work. <code>/interrupt</code> stops the current execution; it is not a safe per-user cancellation token for an arbitrary shared backend. Use an owned isolated backend, verify the active job belongs to this run, and retain diagnostics/partial status. Never clear somebody else's queue. Keep local file resolution within the configured take/input/output roots.

G4 must succeed with external networking unavailable after a fresh backend restart. Disable remote/provider nodes for this local profile and use the runtime's supported offline setting if present; an offline configuration flag alone is not proof. Confirm the test actually uses local weights and loopback only. Keep generated media and source takes separate, with unique run IDs and exact hashes.
