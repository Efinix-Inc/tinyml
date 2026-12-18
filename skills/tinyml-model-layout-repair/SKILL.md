---
name: tinyml-model-layout-repair
description: "Diagnose and, once the user has chosen it, repair a TFLite model whose output layout or export tail is wrong (channel order, reshape/transpose chains, PixelShuffle), writing a separate model file and proving the mapping. Use when output ranks or order disagree with what the model should produce."
---

# tinyml-model-layout-repair

Fix a model's output layout without changing what it learned, in a copy, with proof. Preflight (skill
tinyml-model-preflight) finds the problem and the user picks the fix; continue a fix already chosen without
asking again. Details: `skills/tinyml-model-layout-repair/references/layout-validation.md`.

## Steps
1. **Intended layout.** Output dimensions, channel and spatial order and normalization from the exporter,
   training code or the user. Not from the filename or quantization.
2. **Malformed or unsupported?** A malformed export tail is repaired here; a valid operator the runtime lacks goes
   to skill tinyml-runtime-port.
3. **Repair in a copy.** Write a new `.tflite`, keep the original, record both hashes. Compare the learned
   operators, weights, quantization and connections before the changed tail: they must be identical (renumbered
   indices are fine). Don't change normalization to hide a layout problem.
4. **Prove the mapping** independently of the repair: compare complete output tensors on several distinct,
   meaningful inputs. `scripts/pixelshuffle_reference.py` is a reference for PixelShuffle (depth-to-space).
   Record intentional differences from the malformed output separately.
5. **Hand off:** the new model hash to tinyml-model-deploy, full static and live checks to
   tinyml-inference-validation, framebuffer output to tinyml-vision-integration.

## Traps
- This proves the layout, not training accuracy or image quality (PSNR).
