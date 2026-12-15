# SAM 3 Mask Backfill

简体中文 · [English](README.en.md)

## 简介

修补 SAM 3 视频分割序列中短暂缺失的遮罩与边界框。

**主要功能**

- 用上一张有效蒙版填补缺帧，最长帧数由 `max_fill_frames` 控制
- 可用后续帧的蒙版和边界框向前回填
- 支持重采样和补齐蒙版序列

<a name="catalog"></a>

[查看全部 6 个节点及接线图](docs-cn/nodes.md)

## 示例

<details>
<summary>填补逐帧遮罩的短暂缺口</summary>

分割目标短暂消失时，可以沿用之前的有效遮罩，或借助后续检测结果回填遮罩与边界框。设置连续补帧上限，避免在长遮挡中反复沿用旧轮廓。

相关节点　[SAM3\_Mask Bbox Forward Fill Limit (带最大补帧数)](docs-cn/ports-01.md#node-6)

![填补逐帧遮罩的短暂缺口](docs-cn/art/workflow.svg)

![SAM3_Mask Bbox Forward Fill Limit (带最大补帧数) 接线图](docs-cn/art/node-006.svg)

</details>

<details>
<summary>限制图像长边</summary>

对超过长边上限的 `128 × 96` 图像使用双线性插值，按原比例缩小。

示例节点　[ResizeLongestIfOver 长边超过阈值才缩放](docs-cn/ports-01.md#node-5)

![限制图像长边](docs-cn/art/node-005.svg)

</details>

## ComfyUI 工作流

[限制图像长边 · API JSON](https://github.com/allenflux/comfyui-workflow-checks/blob/main/workflows/126-resize-longest.json)

预览图尺寸应为 `64 × 48` 像素。

<a name="install"></a>

## 安装

先安装 [ComfyUI](https://github.com/Comfy-Org/ComfyUI) 和 `comfy-cli`，将 CLI 指向提供此版本的 Registry。

```bash
comfy node install sam3-mask-backfill-offline@1.0.4 --mode local --no-deps --exit-on-fail
```

`--no-deps` 会跳过依赖安装，运行时使用镜像和包中已有的依赖。重启 ComfyUI 后，双击画布搜索 `SAM3_Mask Bbox Forward Fill Limit (带最大补帧数)`。

参考环境为 Linux x86_64、Python 3.12 和 ComfyUI 0.48.1。

---

[打包说明](PACKAGING.md)

<a name="original"></a>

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
