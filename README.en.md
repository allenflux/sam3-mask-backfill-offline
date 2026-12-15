# SAM 3 Mask Backfill

[简体中文](README.md) · English

## About

Fill brief gaps in SAM 3 video masks and bounding boxes using earlier or later detections. Limit how many consecutive frames can be filled.

**Features**

- Forward fill from the last valid mask with a `max_fill_frames` limit
- Backward filling from a later mask and bounding box
- Mask sequence resampling and padding

<a name="catalog"></a>

[Browse all 6 nodes and wiring diagrams](docs-en/nodes.md)

## Examples

<details>
<summary>Fill short gaps in a mask sequence</summary>

1. Connect the mask sequence.
2. Set the maximum gap length.
3. Fill gaps from earlier frames.
4. Review the affected frame range.

Nodes · [SAM3\_Mask Bbox Forward Fill Limit (带最大补帧数)](docs-en/ports-01.md#node-6)

![Fill short gaps in a mask sequence (Chinese diagram)](docs-cn/art/workflow.svg)

![SAM3_Mask Bbox Forward Fill Limit (带最大补帧数) wiring diagram](docs-cn/art/node-006.svg)

</details>

<details>
<summary>Limit the longest side</summary>

Bilinear interpolation scales a `128 × 96` image down to the long-edge limit while preserving its aspect ratio.

Example node · [ResizeLongestIfOver 长边超过阈值才缩放](docs-en/ports-01.md#node-5)

![Limit the longest side](docs-cn/art/node-005.svg)

</details>

## ComfyUI workflow

[Limit the longest side · API JSON](https://github.com/allenflux/comfyui-workflow-checks/blob/main/workflows/126-resize-longest.json)

The preview should measure `64 × 48` pixels.

<a name="install"></a>

## Installation

Install [ComfyUI](https://github.com/Comfy-Org/ComfyUI) and `comfy-cli`, then configure the CLI to use the registry that hosts this version.

```bash
comfy node install sam3-mask-backfill-offline@1.0.4 --mode local --no-deps --exit-on-fail
```

`--no-deps` skips dependency installation. The package uses the libraries in the image and the bundle. Restart ComfyUI, double-click the canvas and search for `SAM3_Mask Bbox Forward Fill Limit (带最大补帧数)`.

Reference environment · Linux x86_64 · Python 3.12 · ComfyUI 0.48.1

---

[Packaging](PACKAGING.md) · [Original documentation](README.md#original)
