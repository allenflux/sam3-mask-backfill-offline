# sam3 mask backfill

修补 SAM 3 视频分割序列中短暂缺失的遮罩与边界框。可用之前的有效检测向后填充，也可借助后续帧回填，并限制连续补帧的长度。

[节点索引](#catalog)　·　[示例工作流 ↗](https://github.com/allenflux/comfyui-workflow-checks/blob/main/workflows/126-resize-longest.json)　·　[打包说明](PACKAGING.md)　·　[原版说明](#original)

## 使用示例

```mermaid
flowchart LR
    A["接入逐帧遮罩"] --> B["设置最大补帧长度"] --> C["用前帧填补短暂缺口"] --> D["预览缺失区间"]
    style A fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e
    style B fill:#ede9fe,stroke:#8b5cf6,color:#4c1d95
    style C fill:#ede9fe,stroke:#8b5cf6,color:#4c1d95
    style D fill:#ccfbf1,stroke:#0d9488,color:#134e4a
```

## 安装与定位

接口参考版本 **1.0.4**　·　**6** 个节点　·　部署基线 **Linux x86_64 / Python 3.12 / ComfyUI 0.48.1**

在已配置对应 Registry 的 ComfyUI 环境中，使用以下命令安装指定版本。`--no-deps` 会跳过依赖安装，运行时使用镜像和包内提供的依赖。

```bash
comfy node install sam3-mask-backfill-offline@1.0.4 --mode local --no-deps --exit-on-fail
```

重启 ComfyUI 后，在画布上双击并搜索 **SAM3 Mask+BBOX Backfill (Future Fill Forward)**。导入 API 工作流时，用下表中的 `class_type` 核对节点标识。

<a name="catalog"></a>

## 节点索引

点击节点名查看接线图。蓝色表示必填项，橙色表示可选项，绿色表示输出。`COMBO` 表示下拉选择。端口较多时，图中每组展示前四项，完整顺序见图下方的表格。

| 节点接线图 | 工作流 class_type | 必填 / 可选 | 输出类型 |
|:---|:---|---:|:---|
| [SAM3 Mask+BBOX Backfill (Future Fill Forward)](docs-cn/ports-01.md#node-1) | `SAM3_Mask_BBOX_Backfill_Future` | 4 / 0 | `MASK` · `BBOX` |
| [Safe Load Video (FFmpeg Path)](docs-cn/ports-01.md#node-2) | `SafeLoadVideoFFmpegPath` | 5 / 0 | `IMAGE` · `INT` · `AUDIO` … |
| [Reverse Batch（帧数组反转）](docs-cn/ports-01.md#node-3) | `ReverseBatch` | 1 / 1 | `MASK` · `IMAGE` |
| [FrameResamplePad 重采样FPS(可选Mask+可选定长)](docs-cn/ports-01.md#node-4) | `FrameResamplePad` | 3 / 2 | `IMAGE` · `MASK` |
| [ResizeLongestIfOver 长边超过阈值才缩放](docs-cn/ports-01.md#node-5) | `ResizeLongestIfOver` | 3 / 1 | `IMAGE` · `MASK` |
| [SAM3\_Mask Bbox Forward Fill Limit (带最大补帧数)](docs-cn/ports-01.md#node-6) | `SAM3_MaskBboxForwardFillLimit` | 2 / 0 | `MASK` |

<a name="original"></a>

## 原版说明

<details>
<summary>展开查看原有文档、来源与版本说明</summary>

# sam3-mask-backfill-offline

Offline-ready, memory-guarded ComfyUI custom node pack (`sam3_mask_backfill`) prepared for air-gapped deployments and memory-bounded containers.

## Offline & Stability Hardening

- **Preflight RAM/VRAM OOM protection (`_offline_memory.py`)**: Guards large (`>= 64 MiB`) tensor allocations, concatenations, upscales, and batch repeats (`6` call sites) via ComfyUI `comfy.memory_management.check_cpu_allocation` (with cgroup v2/v1 fallback) and GPU free VRAM checks.
- **Zero startup/runtime pip installs**: Removed `install.py` / `requirements.txt` (`dependencies = []` in `pyproject.toml`) and neutralized `0` runtime pip call(s).
- **Offline-first model loading**: Enforced `local_files_only=True` on `0` HuggingFace loader/download call(s) (overridable via `COMFYUI_OFFLINE_ALLOW_DOWNLOAD=1`).
- **CPU-only & headless safety**: Guarded `0` `torch.cuda.empty_cache()` call(s) and `0` top-level `PromptServer.instance` reference(s).
- **Public sanitization**: 公开化元数据脱敏.
- **Built-in offline fallbacks**: none required.


</details>
