# SAM 3 Mask Backfill · Node index

[Back to README](../README.en.md) · [简体中文](../docs-cn/nodes.md)

Nodes are grouped by ComfyUI menu. Select a node for its wiring diagram, parameters and outputs. Use the exact `class_type` in API workflows.

Solid lines indicate required inputs and outputs. Dashed lines indicate optional inputs. Diagrams show up to four ports per group. The tables list every port in order.

<details>
<summary>Jump to a menu</summary>

- [SAM3/Video Mask Helper](#group-1) (1)
- [Video Helper Suite 🎥🅥🅗🅢/SafeLoader](#group-2) (1)
- [batch](#group-3) (1)
- [image/sequence](#group-4) (2)
- [video/mask](#group-5) (1)

</details>

<a name="group-1"></a>

### SAM3/Video Mask Helper

| Node | Workflow ID (class_type) | Required / optional | Outputs |
|:---|:---|---:|:---|
| [SAM3 Mask+BBOX Backfill (Future Fill Forward)](ports-01.md#node-1) | `SAM3_Mask_BBOX_Backfill_Future` | 4 / 0 | `MASK` · `BBOX` |

<a name="group-2"></a>

### Video Helper Suite 🎥🅥🅗🅢/SafeLoader

| Node | Workflow ID (class_type) | Required / optional | Outputs |
|:---|:---|---:|:---|
| [Safe Load Video (FFmpeg Path)](ports-01.md#node-2) | `SafeLoadVideoFFmpegPath` | 5 / 0 | `IMAGE` · `INT` · `AUDIO` … |

<a name="group-3"></a>

### batch

| Node | Workflow ID (class_type) | Required / optional | Outputs |
|:---|:---|---:|:---|
| [Reverse Batch（帧数组反转）](ports-01.md#node-3) | `ReverseBatch` | 1 / 1 | `MASK` · `IMAGE` |

<a name="group-4"></a>

### image/sequence

| Node | Workflow ID (class_type) | Required / optional | Outputs |
|:---|:---|---:|:---|
| [FrameResamplePad 重采样FPS(可选Mask+可选定长)](ports-01.md#node-4) | `FrameResamplePad` | 3 / 2 | `IMAGE` · `MASK` |
| [ResizeLongestIfOver 长边超过阈值才缩放](ports-01.md#node-5) | `ResizeLongestIfOver` | 3 / 1 | `IMAGE` · `MASK` |

<a name="group-5"></a>

### video/mask

| Node | Workflow ID (class_type) | Required / optional | Outputs |
|:---|:---|---:|:---|
| [SAM3\_Mask Bbox Forward Fill Limit (带最大补帧数)](ports-01.md#node-6) | `SAM3_MaskBboxForwardFillLimit` | 2 / 0 | `MASK` |
