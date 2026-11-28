# Local AI Image & Video Generation — LoRA & RTX 5070 Feasibility

**Status:** Research documented; generative-media integration proposed; no local benchmark run for this research.

**Recorded:** 2026-11-23 · America/Toronto.

**Original Notion source (history/input):** [Read the retained source](https://app.notion.com/p/4224618ed15b818492f8d461e6d4c876?pvs=204).

**Engineering entry point:** [Current records and task recovery](../ENGINEERING.md).

## 1. Answer and status

**Yes: the project’s stated PC can run suitable local image-generation models, selected video-generation workflows, and some character/style LoRA training configurations. A custom application can use those models locally.**

**Commercial character image/video apps generally do not disclose their underlying models, providers, or personalization method; whether a given app uses LoRA cannot be established from its marketing.**

This is a source-backed research record of the conversation, filed at Design constraint in WraithRig. Publishing this record does not select a production model, start implementation, or add generative media to WraithRig's approved first-release requirements. No model installation, training, image/video benchmark, or new hardware test was performed for this research.

Expected result of this documentation: another agent can explain the distinction between the application and models, locate concrete local options, and evaluate a future WraithRig integration without inventing a commercial app's internals or treating minimum memory requirements as measured performance.

## 2. Questions and user intent

maintainer referred to a commercial AI image-and-video generation app that creates a personal character from a few photos, and asked:

- Is this an AI model, an application, or both?
- Does it use LoRA?
- Could equivalent software be built and run on his own computer?
- Can the actual generation model run locally, rather than the interface merely calling a remote service?
- Where the implementation is unknown, say so explicitly instead of inventing an explanation.

The subsequent instruction was to document the discussion in the existing WraithRig Notion project and GitHub repository. Technical claims below come from the linked official model and tool documentation, not from any app's advertising.

## 3. Application, model, and LoRA are different components

| Component | What it does | Meaning for a local implementation |
| --- | --- | --- |
| Application | Provides uploads, prompts, character selection, templates, job controls, and a gallery. | Can be a native desktop interface or a browser interface backed by a local process. |
| Base image/video model | Contains learned weights used to generate or edit media. | Downloadable weights and a compatible runtime allow the GPU to perform generation on the PC. |
| LoRA | A trained adaptation used with a compatible base model. It can specialize generation for a character, person, or style. | Optional customization; it is not a complete standalone generator. |
| Reference-image conditioning | Guides generation using an image supplied at generation time. | Can provide identity or visual guidance without training a new personal LoRA. |

LoRA means Low-Rank Adaptation. It trains a small set of added parameters while keeping the original base weights fixed. The result is loaded with the appropriate base model during generation. Training a personal adapter therefore differs from training an entire general-purpose visual model from scratch. [Hugging Face LoRA documentation](https://huggingface.co/docs/diffusers/training/lora)

A possible character workflow is: collect example photos, train a compatible LoRA, load that adapter with the base image model, and generate scenes from prompts. A separate image-to-video workflow can then animate a selected image. This is a possible local design, **not a verified description of any commercial app's backend**.

LoRA is not required for all personalization. InstantID provides a concrete example of identity-preserving generation from a reference image without per-person fine-tuning. Its existence demonstrates why an upload-and-personalize interface alone is not proof of LoRA training. [Official InstantID repository](https://github.com/instantX-research/InstantID)

## 4. What is and is not known about commercial character apps

| Claim | Evidence and standing |
| --- | --- |
| Such apps offer image and video generation from a personal character. | Typical advertised capability; not examined further here. |
| They ask for a few photos and describe character setup as training. | Vendor terminology; it does not disclose which parameters, if any, are trained per user. |
| They use LoRA, a particular FLUX/Stable Diffusion/Wan model, or a particular hosting provider. | **Unverified. No such implementation claim is made here.** |
| Their backend can be downloaded and run locally. | **Not established.** The local examples in this document are alternatives for the same category of task, not identified components of any app. |
| A local alternative will match a commercial app's quality, speed, or character consistency. | **Not established.** No controlled comparison was performed. |

The earlier conversational description that such an app “trains your character” repeated vendor wording. It did not verify a technical training method. Do not upgrade that wording into a confirmed LoRA architecture.

## 5. Hardware and concrete local feasibility

### Hardware basis

maintainer previously stated an RTX 5070 and 32 GB system RAM. WraithRig's existing repository also records a historical host inventory with a Ryzen 9 5900XT, approximately 32 GiB RAM, and an RTX 5070 reporting 12,227 MiB VRAM. That is prior project evidence, **not a fresh measurement from this research session**. [Repository hardware record](https://github.com/KennyG1990/wraithrig/blob/ea4b39cf7810bbf1579dc756ee452e15900859be/BACKLOG.md)

NVIDIA specifies **12 GB GDDR7** for the standard desktop RTX 5070. GPU VRAM and the computer's 32 GB system RAM are separate memory pools; they cannot be treated as one equally fast 44 GB GPU allocation. [NVIDIA specifications](https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5070-family/)

### Documented examples

| Workload | Concrete example | Published requirement | What can reasonably be concluded |
| --- | --- | --- | --- |
| Local image generation and editing | FLUX 3 Image Klein, INT8 build | Black Forest Labs states that it runs with as little as 8 GB VRAM in ComfyUI or Diffusers. | The RTX 5070 exceeds the published VRAM floor for that configuration. This does not guarantee every resolution or batch size fits. |
| Character/style LoRA training | FLUX.2 klein 4B Base | The official training guide lists an NVIDIA GPU with 12 GB VRAM and 32 GB system RAM. | The recorded hardware matches those minimums. Training settings, software compatibility, dataset quality, and memory optimizations still require qualification. |
| Local text-to-video and image-to-video | Wan2.2 TI2V-5B through ComfyUI's documented workflow | ComfyUI says the 5B version should fit in 8 GB VRAM using native offloading. | A relevant local video workflow exists below the GPU's nominal VRAM capacity. This is specific to that runtime/workflow and is not a claim about every Wan installation. |

Sources: [FLUX 3 Image Klein announcement](https://bfl.ai/blog/flux-3-image-klein); [FLUX.2 klein training guide](https://docs.bfl.ai/flux_2/flux2_klein_training); [BFL local hardware guidance](https://help.bfl.ai/articles/7108141705-can-i-run-or-fine-tune-flux-2-klein-locally); [ComfyUI Wan2.2 workflow](https://docs.comfy.org/tutorials/video/wan/wan2_2).

Quantization, such as an INT8 build, represents model weights with reduced numerical precision to reduce memory use. Offloading moves components between GPU memory and system RAM as needed. These techniques help a workload fit; transfers, settings, and implementation choices can affect performance. ComfyUI documents support for quantized models and VRAM/RAM management. [ComfyUI repository](https://github.com/Comfy-Org/ComfyUI)

### Practical limits of the evidence

- No exact render time is claimed for this RTX 5070. Benchmarks on a 4070, 4090, or 5090 are not measurements of the project’s machine.
- The 8 GB Wan statement is a GPU-memory claim. The guide does not establish that every resolution, clip length, or concurrent workload will fit within 32 GB system RAM.
- Local feasibility does not establish feature parity with a commercial app, reliable long-form video production, automatic synchronized audio, or perfect identity retention.
- The FLUX.2 4B training requirement does not apply to every model. The same guide lists approximately 22 GB VRAM and 64 GB RAM for its 9B training configuration.
- Image generation, image editing, LoRA training, and video generation are distinct workloads. Success in one does not qualify all the others.

## 6. Could a custom application run the generation locally?

Yes. A possible arrangement is an application interface that submits jobs to a **local ComfyUI backend**, which loads the selected models on the user's PC. ComfyUI already provides image/video workflows, LoRA and adapter loading, memory management, job queueing, a local API, and offline operation. A custom interface can use that infrastructure instead of implementing all model execution itself. [Official ComfyUI repository](https://github.com/Comfy-Org/ComfyUI)

An initial personal application could expose:

- Select a local model and, where relevant, a compatible character/style LoRA.
- Enter a prompt or choose a saved template.
- Supply a reference image or select a generated image for animation.
- Queue a job, inspect progress, cancel it, and review the saved result.
- Retain the model identifiers, settings, source image, and generation recipe with the output.

This is an illustrative software design, not an accepted implementation plan. Model downloads and installation may require internet access. After the required assets are available, local workflows can perform the actual inference offline; a browser-based interface does not by itself mean the generation is cloud-hosted. ComfyUI also offers optional remote services, so a future implementation must deliberately select local workflows to preserve WraithRig's offline intent.

## 7. How this relates to WraithRig

WraithRig's established purposes are **Play**, using webcam movement for game input, and **Capture**, recording movement for a compatible rigged character and animation handoff. The published GitHub README at the inspected commit describes a Windows webcam/head-tracking preview. Generative image/video features are not established by that implementation. [Inspected README](https://github.com/KennyG1990/wraithrig/blob/ea4b39cf7810bbf1579dc756ee452e15900859be/README.md)

The existing project documentation remains authoritative for current scope and qualification status. This research identifies a possible additional creative workflow:

| Possible use | Potential relationship | Boundary that must remain explicit |
| --- | --- | --- |
| Generate character reference images, backgrounds, or scene concepts | Could complement animation preparation. | A generated image is not automatically a rigged 3D character or a usable skeleton. |
| Animate a still image into a video clip | Could provide a separate media-creation workflow. | A generated video is not an exported motion take, armature animation, or facial-control curve set. |
| Personalize repeated character imagery | A compatible LoRA or reference-conditioning method could help. | Identity consistency needs evaluation; it is not guaranteed by selecting a technique. |
| Use recorded performance to guide generated media | A future research direction. | Plain text-to-video or image-to-video support does not prove that WraithRig's skeleton/finger/facial data can control it. A separate compatible conditioning path must be demonstrated. |

If this becomes an implementation task later, a separate local generation worker/backend could protect the existing real-time tracking path from long-running generation jobs. GPU/CPU contention and cancellation would need actual measurements. This is a proposed integration boundary, not evidence that it has been built.

The research does not replace the current Play/Capture requirements, declare the animation pipeline complete, or change the project's offline requirement.

## 8. Agent handoff for a separately commissioned evaluation

**Status: research documented; implementation and local model validation not started by this task.**

Before making an implementation claim, an agent should:

1. Read the current WraithRig README, project charter, architecture, animation chapter, and backlog. Recheck the working branch and local state rather than assuming this inspected snapshot is current.
2. Confirm the actual GPU, free VRAM, available RAM/storage, operating system, and compatible GPU software stack.
3. Recheck the chosen model's official weights, runtime instructions, and license. Record exact model/version identifiers and the settings used.
4. Demonstrate one local image-generation workflow and one local image-to-video workflow. Measure peak VRAM/RAM, output dimensions/frame count, elapsed time, errors, and cancellation behavior.
5. Evaluate a small character LoRA only if character customization is in the commissioned scope. Record the compatible base model, dataset provenance, training settings, and output evaluation.
6. Test operation with the network disconnected after assets are prepared, and establish whether generation interferes with live tracking.
7. Report observed results separately from vendor specifications and engineering inference. Preserve failed trials and limitations instead of marking the whole feature supported after one successful image.
8. Keep claims about any commercial app separate from an independently implemented local pipeline.

Expected evaluation output, if requested later: a reproducible workflow, saved examples, measured resource/time results, a documented compatibility boundary, and an updated implementation proposal. No agent is assigned to execute that evaluation by this research publication.

## 9. Sources and provenance

External sources were checked during the discussion on **2026-11-23, America/Toronto**. These are upstream capability statements, not benchmarks performed on the test machine.

| Source | Supports |
| --- | --- |
| [Hugging Face Diffusers: LoRA](https://huggingface.co/docs/diffusers/training/lora) | Low-rank training mechanics and use with a base model. |
| [InstantID official repository](https://github.com/instantX-research/InstantID) | Identity conditioning without per-person fine-tuning. |
| [NVIDIA RTX 5070 specifications](https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5070-family/) | Standard desktop RTX 5070 VRAM capacity. |
| [Black Forest Labs: FLUX 3 Image Klein](https://bfl.ai/blog/flux-3-image-klein) | Open weights, local inference, and INT8 memory claim. |
| [BFL: FLUX.2 klein training](https://docs.bfl.ai/flux_2/flux2_klein_training) | Character/style LoRA training and 4B/9B hardware requirements. |
| [BFL: Running and fine-tuning locally](https://help.bfl.ai/articles/7108141705-can-i-run-or-fine-tune-flux-2-klein-locally) | Local weights and the explicit 12 GB VRAM/32 GB RAM example. |
| [ComfyUI: Wan2.2 native workflow](https://docs.comfy.org/tutorials/video/wan/wan2_2) | TI2V-5B text/image-to-video workflow and 8 GB VRAM offloading statement. |
| [ComfyUI official repository](https://github.com/Comfy-Org/ComfyUI) | Local API, image/video workflows, adapters, memory management, and offline execution. |
| [WraithRig README at inspected commit](https://github.com/KennyG1990/wraithrig/blob/ea4b39cf7810bbf1579dc756ee452e15900859be/README.md) | Published project purpose and implementation context. |
| [WraithRig BACKLOG at inspected commit](https://github.com/KennyG1990/wraithrig/blob/ea4b39cf7810bbf1579dc756ee452e15900859be/BACKLOG.md) | Historical hardware inventory and qualification context. |

## 10. Record of this publication

- Captures the user's questions, the researched explanation, and the instruction to file it in WraithRig.
- Separates confirmed upstream facts, unknown commercial-app internals, proposed integration ideas, and future validation.
- Publishes matching research in the WraithRig Notion project and GitHub documentation, with navigation links.
- Does not install models, train adapters, modify application behavior, or claim an approved scope change.

## Follow-up source reconciliation — 2026-11-28

The Notion counterpart added a 2026-11-23 follow-up linking the [WR-AI-POC-01 execution pack](../plans/WR-AI-POC-01.md), including its capture/replay, motion-fidelity and integration gates. The generic model examples above remain background options, not prerequisites for that trial. The pack is documented; installation and local tests are not claimed. Related project contracts: [architecture](../specification/03-architecture.md), [animation](../specification/04-animation-pipeline.md). Current trial status is maintained only in [issue #3](https://github.com/KennyG1990/wraithrig/issues/3).
