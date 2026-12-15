# SAM 3 Mask Backfill · 节点索引

[返回项目首页](../README.md) · [English](../docs-en/nodes.md)

按 ComfyUI 菜单分组。点击节点名查看接线图、参数和输出。导入 API 工作流时请使用 `class_type` 列中的标识。

接线图用实线表示必填输入和输出，虚线表示可选输入。每组最多画出四个端口，完整顺序见图下方的表格。

<details>
<summary>跳转到菜单分组</summary>

- [SAM3/Video Mask Helper](#group-1) (1)
- [Video Helper Suite 🎥🅥🅗🅢/SafeLoader](#group-2) (1)
- [batch](#group-3) (1)
- [image/sequence](#group-4) (2)
- [video/mask](#group-5) (1)

</details>

<a name="group-1"></a>

### SAM3/Video Mask Helper

| 节点接线图 | 工作流 class_type | 必填 / 可选 | 输出类型 |
|:---|:---|---:|:---|
| [SAM3 Mask+BBOX Backfill (Future Fill Forward)](ports-01.md#node-1) | `SAM3_Mask_BBOX_Backfill_Future` | 4 / 0 | `MASK` · `BBOX` |

<a name="group-2"></a>

### Video Helper Suite 🎥🅥🅗🅢/SafeLoader

| 节点接线图 | 工作流 class_type | 必填 / 可选 | 输出类型 |
|:---|:---|---:|:---|
| [Safe Load Video (FFmpeg Path)](ports-01.md#node-2) | `SafeLoadVideoFFmpegPath` | 5 / 0 | `IMAGE` · `INT` · `AUDIO` … |

<a name="group-3"></a>

### batch

| 节点接线图 | 工作流 class_type | 必填 / 可选 | 输出类型 |
|:---|:---|---:|:---|
| [Reverse Batch（帧数组反转）](ports-01.md#node-3) | `ReverseBatch` | 1 / 1 | `MASK` · `IMAGE` |

<a name="group-4"></a>

### image/sequence

| 节点接线图 | 工作流 class_type | 必填 / 可选 | 输出类型 |
|:---|:---|---:|:---|
| [FrameResamplePad 重采样FPS(可选Mask+可选定长)](ports-01.md#node-4) | `FrameResamplePad` | 3 / 2 | `IMAGE` · `MASK` |
| [ResizeLongestIfOver 长边超过阈值才缩放](ports-01.md#node-5) | `ResizeLongestIfOver` | 3 / 1 | `IMAGE` · `MASK` |

<a name="group-5"></a>

### video/mask

| 节点接线图 | 工作流 class_type | 必填 / 可选 | 输出类型 |
|:---|:---|---:|:---|
| [SAM3\_Mask Bbox Forward Fill Limit (带最大补帧数)](ports-01.md#node-6) | `SAM3_MaskBboxForwardFillLimit` | 2 / 0 | `MASK` |
