# SAM 3 Mask Backfill · Node reference

[Node index](nodes.md)

| Node | Workflow ID (class_type) | Required / optional | Outputs |
|:---|:---|---:|:---|
| [SAM3 Mask+BBOX Backfill (Future Fill Forward)](#node-1) | `SAM3_Mask_BBOX_Backfill_Future` | 4 / 0 | `MASK` · `BBOX` |
| [Safe Load Video (FFmpeg Path)](#node-2) | `SafeLoadVideoFFmpegPath` | 5 / 0 | `IMAGE` · `INT` · `AUDIO` … |
| [Reverse Batch（帧数组反转）](#node-3) | `ReverseBatch` | 1 / 1 | `MASK` · `IMAGE` |
| [FrameResamplePad 重采样FPS(可选Mask+可选定长)](#node-4) | `FrameResamplePad` | 3 / 2 | `IMAGE` · `MASK` |
| [ResizeLongestIfOver 长边超过阈值才缩放](#node-5) | `ResizeLongestIfOver` | 3 / 1 | `IMAGE` · `MASK` |
| [SAM3\_Mask Bbox Forward Fill Limit (带最大补帧数)](#node-6) | `SAM3_MaskBboxForwardFillLimit` | 2 / 0 | `MASK` |

<a name="node-1"></a>

### SAM3 Mask+BBOX Backfill (Future Fill Forward)

Workflow ID `SAM3_Mask_BBOX_Backfill_Future` · Menu `SAM3/Video Mask Helper`

![SAM3 Mask+BBOX Backfill (Future Fill Forward) · wiring diagram](../docs-cn/art/node-001.svg)

| Direction | Port or parameter | Type | Values or description |
|:---|:---|:---|:---|
| Required | `MASK` | `MASK` | Mask |
| Required | `BBOX` | `BBOX` | — |
| Required | `mask_threshold` | `FLOAT` | 0.0 to 1.0 |
| Required | `max_gap` | `INT` | 0 to 100 |
| Output 1 | `MASK` | `MASK` | Mask |
| Output 2 | `BBOX` | `BBOX` | — |

<a name="node-2"></a>

### Safe Load Video (FFmpeg Path)

Workflow ID `SafeLoadVideoFFmpegPath` · Menu `Video Helper Suite 🎥🅥🅗🅢/SafeLoader`

![Safe Load Video (FFmpeg Path) · wiring diagram](../docs-cn/art/node-002.svg)

| Direction | Port or parameter | Type | Values or description |
|:---|:---|:---|:---|
| Required | `video` | `STRING` | Text |
| Required | `force_rate` | `FLOAT` | 0.0 to 120.0 |
| Required | `frame_load_cap` | `INT` | 0 to 100000 |
| Required | `skip_first_frames` | `INT` | 0 to 100000 |
| Required | `select_every_nth` | `INT` | 1 to 100 |
| Output 1 | `IMAGE` | `IMAGE` | Image batch |
| Output 2 | `frame_count` | `INT` | Integer |
| Output 3 | `audio` | `AUDIO` | Audio |
| Output 4 | `video_info` | `VHS_VIDEOINFO` | — |

<a name="node-3"></a>

### Reverse Batch（帧数组反转）

Workflow ID `ReverseBatch` · Menu `batch`

![Reverse Batch（帧数组反转） · wiring diagram](../docs-cn/art/node-003.svg)

| Direction | Port or parameter | Type | Values or description |
|:---|:---|:---|:---|
| Required | `batch` | `MASK` | Mask |
| Optional | `image` | `IMAGE` | Image batch |
| Output 1 | `MASK` | `MASK` | Mask |
| Output 2 | `IMAGE` | `IMAGE` | Image batch |

<a name="node-4"></a>

### FrameResamplePad 重采样FPS(可选Mask+可选定长)

Workflow ID `FrameResamplePad` · Menu `image/sequence`

![FrameResamplePad 重采样FPS(可选Mask+可选定长) · wiring diagram](../docs-cn/art/node-004.svg)

| Direction | Port or parameter | Type | Values or description |
|:---|:---|:---|:---|
| Required | `images` | `IMAGE` | Image batch |
| Required | `source_fps` | `FLOAT` | 1.0 to 120.0 |
| Required | `target_fps` | `FLOAT` | 1.0 to 120.0 |
| Optional | `masks` | `MASK` | Mask |
| Optional | `target_total_frames` | `INT` | 0 to 99999 |
| Output 1 | `images` | `IMAGE` | Image batch |
| Output 2 | `masks` | `MASK` | Mask |

<a name="node-5"></a>

### ResizeLongestIfOver 长边超过阈值才缩放

Workflow ID `ResizeLongestIfOver` · Menu `image/sequence`

![ResizeLongestIfOver 长边超过阈值才缩放 · wiring diagram](../docs-cn/art/node-005.svg)

| Direction | Port or parameter | Type | Values or description |
|:---|:---|:---|:---|
| Required | `images` | `IMAGE` | Image batch |
| Required | `max_longer` | `INT` | 64 to 8192 |
| Required | `interp_mode` | `COMBO` | Dropdown |
| Optional | `masks` | `MASK` | Mask |
| Output 1 | `images` | `IMAGE` | Image batch |
| Output 2 | `masks` | `MASK` | Mask |

<a name="node-6"></a>

### SAM3\_Mask Bbox Forward Fill Limit (带最大补帧数)

Workflow ID `SAM3_MaskBboxForwardFillLimit` · Menu `video/mask`

![SAM3_Mask Bbox Forward Fill Limit (带最大补帧数) · wiring diagram](../docs-cn/art/node-006.svg)

| Direction | Port or parameter | Type | Values or description |
|:---|:---|:---|:---|
| Required | `mask` | `MASK` | Mask |
| Required | `max_fill_frames` | `INT` | 1 to 100 |
| Output 1 | `filled_mask` | `MASK` | Mask |

[Node index](nodes.md)
