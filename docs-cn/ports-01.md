# SAM 3 Mask Backfill · 接线图册

[返回节点索引](../README.md#catalog)

| 节点接线图 | 工作流 class_type | 必填 / 可选 | 输出类型 |
|:---|:---|---:|:---|
| [SAM3 Mask+BBOX Backfill (Future Fill Forward)](#node-1) | `SAM3_Mask_BBOX_Backfill_Future` | 4 / 0 | `MASK` · `BBOX` |
| [Safe Load Video (FFmpeg Path)](#node-2) | `SafeLoadVideoFFmpegPath` | 5 / 0 | `IMAGE` · `INT` · `AUDIO` … |
| [Reverse Batch（帧数组反转）](#node-3) | `ReverseBatch` | 1 / 1 | `MASK` · `IMAGE` |
| [FrameResamplePad 重采样FPS(可选Mask+可选定长)](#node-4) | `FrameResamplePad` | 3 / 2 | `IMAGE` · `MASK` |
| [ResizeLongestIfOver 长边超过阈值才缩放](#node-5) | `ResizeLongestIfOver` | 3 / 1 | `IMAGE` · `MASK` |
| [SAM3\_Mask Bbox Forward Fill Limit (带最大补帧数)](#node-6) | `SAM3_MaskBboxForwardFillLimit` | 2 / 0 | `MASK` |

<a name="node-1"></a>

### SAM3 Mask+BBOX Backfill (Future Fill Forward)

工作流标识 `SAM3_Mask_BBOX_Backfill_Future`　·　菜单 `SAM3/Video Mask Helper`

![SAM3 Mask+BBOX Backfill (Future Fill Forward) · 接线图](art/node-001.svg)

| 方向 | 端口或参数 | 数据类型 | 说明或取值 |
|:---|:---|:---|:---|
| 必填 | `MASK` | `MASK` | 遮罩 |
| 必填 | `BBOX` | `BBOX` | — |
| 必填 | `mask_threshold` | `FLOAT` | 0.0 ～ 1.0 |
| 必填 | `max_gap` | `INT` | 0 ～ 100 |
| 输出 1 | `MASK` | `MASK` | 遮罩 |
| 输出 2 | `BBOX` | `BBOX` | — |

<a name="node-2"></a>

### Safe Load Video (FFmpeg Path)

工作流标识 `SafeLoadVideoFFmpegPath`　·　菜单 `Video Helper Suite 🎥🅥🅗🅢/SafeLoader`

![Safe Load Video (FFmpeg Path) · 接线图](art/node-002.svg)

| 方向 | 端口或参数 | 数据类型 | 说明或取值 |
|:---|:---|:---|:---|
| 必填 | `video` | `STRING` | 文本 |
| 必填 | `force_rate` | `FLOAT` | 0.0 ～ 120.0 |
| 必填 | `frame_load_cap` | `INT` | 0 ～ 100000 |
| 必填 | `skip_first_frames` | `INT` | 0 ～ 100000 |
| 必填 | `select_every_nth` | `INT` | 1 ～ 100 |
| 输出 1 | `IMAGE` | `IMAGE` | 图像批次 |
| 输出 2 | `frame_count` | `INT` | 整数 |
| 输出 3 | `audio` | `AUDIO` | 音频 |
| 输出 4 | `video_info` | `VHS_VIDEOINFO` | — |

<a name="node-3"></a>

### Reverse Batch（帧数组反转）

工作流标识 `ReverseBatch`　·　菜单 `batch`

![Reverse Batch（帧数组反转） · 接线图](art/node-003.svg)

| 方向 | 端口或参数 | 数据类型 | 说明或取值 |
|:---|:---|:---|:---|
| 必填 | `batch` | `MASK` | 遮罩 |
| 可选 | `image` | `IMAGE` | 图像批次 |
| 输出 1 | `MASK` | `MASK` | 遮罩 |
| 输出 2 | `IMAGE` | `IMAGE` | 图像批次 |

<a name="node-4"></a>

### FrameResamplePad 重采样FPS(可选Mask+可选定长)

工作流标识 `FrameResamplePad`　·　菜单 `image/sequence`

![FrameResamplePad 重采样FPS(可选Mask+可选定长) · 接线图](art/node-004.svg)

| 方向 | 端口或参数 | 数据类型 | 说明或取值 |
|:---|:---|:---|:---|
| 必填 | `images` | `IMAGE` | 图像批次 |
| 必填 | `source_fps` | `FLOAT` | 1.0 ～ 120.0 |
| 必填 | `target_fps` | `FLOAT` | 1.0 ～ 120.0 |
| 可选 | `masks` | `MASK` | 遮罩 |
| 可选 | `target_total_frames` | `INT` | 0 ～ 99999 |
| 输出 1 | `images` | `IMAGE` | 图像批次 |
| 输出 2 | `masks` | `MASK` | 遮罩 |

<a name="node-5"></a>

### ResizeLongestIfOver 长边超过阈值才缩放

工作流标识 `ResizeLongestIfOver`　·　菜单 `image/sequence`

![ResizeLongestIfOver 长边超过阈值才缩放 · 接线图](art/node-005.svg)

| 方向 | 端口或参数 | 数据类型 | 说明或取值 |
|:---|:---|:---|:---|
| 必填 | `images` | `IMAGE` | 图像批次 |
| 必填 | `max_longer` | `INT` | 64 ～ 8192 |
| 必填 | `interp_mode` | `COMBO` | 下拉选项 |
| 可选 | `masks` | `MASK` | 遮罩 |
| 输出 1 | `images` | `IMAGE` | 图像批次 |
| 输出 2 | `masks` | `MASK` | 遮罩 |

<a name="node-6"></a>

### SAM3\_Mask Bbox Forward Fill Limit (带最大补帧数)

工作流标识 `SAM3_MaskBboxForwardFillLimit`　·　菜单 `video/mask`

![SAM3_Mask Bbox Forward Fill Limit (带最大补帧数) · 接线图](art/node-006.svg)

| 方向 | 端口或参数 | 数据类型 | 说明或取值 |
|:---|:---|:---|:---|
| 必填 | `mask` | `MASK` | 遮罩 |
| 必填 | `max_fill_frames` | `INT` | 1 ～ 100 |
| 输出 1 | `filled_mask` | `MASK` | 遮罩 |

[返回节点索引](../README.md#catalog)
