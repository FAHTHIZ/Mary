# 14. Performance baseline: method, blocker and capture plan

December 2026. Deliverable 3 of [research/12](12_PHOTOREALISM_AND_PERFORMANCE_RESEARCH.md) §12.

## The blocker

No frame time in this repository describes real hardware. Every render so far ran on Mesa lavapipe (software Vulkan on the CPU) in a cloud sandbox with 2 cores and no GPU. research/12 §10 forbids using lavapipe timings as GPU performance, and this document doesn't.

What lavapipe can measure honestly is **workload**: draw calls, triangles, visible meshes, shadow batches and triangles, transparent layers, render passes, entities, and GPU memory the renderer holds. These come from `victus run --profile` and, at a fixed seed, are identical from run to run (VICTUS `docs/PERFORMANCE_STRATEGY.md`, "Performance budgets"). They don't depend on the device, so they are the baseline until a phone is available, and every optimization in [15](15_REALISM_IMPLEMENTATION_ROADMAP.md) reports them before and after.

## Workload counters (lavapipe, functional only)

Captured with:

```
victus run game --frames 120 --width 640 --height 360 --quality <tier> --no-hot-reload --profile
```

from the start position (Paul's room, 1:58 AM). The table is filled from the JSON in `design/perf/` and committed with the capture. Frame times are listed only to show that lavapipe is not a target.

The first capture is recorded in the "Captures" section below, together with the commit it was taken at.

## Benchmark views (research/12 §10)

Each view is a fixed camera set with `--print`/script hooks, so before/after runs see identical frames:

| Id | View | Why |
|---|---|---|
| B1 | Mary's bedroom from the door, lamp on, Mary in frame | Character cost (63 k-triangle skin, SSS), the room's two lights |
| B2 | Upstairs hall facing the hall mirror | The one planar reflection per frame, worst case |
| B3 | 1979 kitchen from the doorway | Densest prop set (cabinets, Kelvinator, scanned furniture) |
| B4 | Front-room window during a lightning flash | Lightning directional + interior response, glass |
| B5 | Route: Paul's room → hall → stairs → kitchen → cellar (scripted walk) | Representative play, streaming of nothing (single scene) |
| B6 | Worst case: hall mirror with Mary's door open, three lamps lit, flashlight on | Reflections + shadows + characters at once |

## Capture plan on real hardware

1. Build the Android APK (`victus export game --target android`), VICTUS CI already produces APKs (never installed on a device: VICTUS KNOWN_LIMITATIONS "Android").
2. Devices, one per VICTUS device class: Low (Mali-G52/G57 or Adreno 610), Medium (Mali-G610 or Adreno 642L/710), High (Mali-G715/Adreno 7xx). G-44 targets 30 fps on Medium.
3. For each tier and view: 3 runs of 120 s after a 60 s warm-up, then one sustained 20-minute run of B5 in a loop for thermals.
4. Record: device, Android version, GPU driver version, resolution, render scale, quality tier, commit of Mary and VICTUS; CPU frame time from the VICTUS profiler (Chrome trace export); GPU time from the vendor tool (Arm Performance Studio / Streamline for Mali, Snapdragon Profiler or AGI for Adreno), because VICTUS has no GPU timestamps; average, median, p95 and p99 frame time; frame-pacing hitches over 2x median; memory (`dumpsys meminfo`); thermal status (`dumpsys thermalservice`) and clock throttling over the sustained run.
5. Raw traces go to `design/perf/<device>/<date>/`, a summary row to this document.

## What would unblock it

One mid-range Android phone with USB debugging, or a desktop with a real Vulkan GPU for a first desktop baseline. Until then, the honest statements are: "the workload is N draws and M triangles" and "it runs functionally on Vulkan (lavapipe) and the GLES path on Mesa".

## Captures

(Filled by the first capture commit; see the git history of this file.)
