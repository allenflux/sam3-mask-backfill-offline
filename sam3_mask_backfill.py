
# [comfyui-offline] 运行前内存预检与离线安全辅助加载
def _load_offline_mem_helper():
    import importlib.util as _iu, os as _os, sys as _sys
    _k = '_comfy_offline_mem_e5e1592975'
    _m = _sys.modules.get(_k)
    if _m is None:
        _p = _os.path.normpath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '.', '_offline_memory.py'))
        _sp = _iu.spec_from_file_location(_k, _p)
        _m = _iu.module_from_spec(_sp)
        _sys.modules[_k] = _m
        _sp.loader.exec_module(_m)
    return _m
_om = _load_offline_mem_helper()
import torch

class SAM3_Mask_BBOX_Backfill_Future:
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "MASK": ("MASK",),
                "BBOX": ("BBOX",),
                "mask_threshold": ("FLOAT", {"default": 0.0, "min": 0.0, "max": 1.0, "step": 0.01}),
                "max_gap": ("INT", {"default": 10, "min": 0, "max": 100, "step": 1}),
            },
        }

    RETURN_TYPES = ("MASK", "BBOX")
    RETURN_NAMES = ("MASK", "BBOX")
    FUNCTION = "backfill_from_future"
    CATEGORY = "SAM3/Video Mask Helper"

    def is_invalid(self, mask_frame: torch.Tensor, thresh: float) -> bool:
        mask_empty = torch.max(mask_frame) <= thresh
        return mask_empty 

    def backfill_from_future(self, MASK: torch.Tensor, BBOX: list, mask_threshold: float, max_gap: int):
        # MASK: [F, H, W] tensor
        # BBOX: list, len=F, each item [x1,y1,x2,y2]
        num_frames = MASK.shape[0]
        mask_out = MASK.clone()
        bbox_out = BBOX.copy() # todo Box和帧的数量对不上

        print(f"num_frames:{num_frames}, box:{len(BBOX)}")
        valid_indices = []
        for i in range(num_frames):
            if not self.is_invalid(MASK[i], mask_threshold):
                valid_indices.append(i)

        if len(valid_indices) == 0:
            return (mask_out, bbox_out)

        v_ptr = 0
        total_valid = len(valid_indices)

        for f_idx in range(num_frames):
            if v_ptr < total_valid and valid_indices[v_ptr] == f_idx:
                v_ptr += 1
                continue

            if v_ptr >= total_valid:
                continue

            future_valid_idx = valid_indices[v_ptr]
            gap = future_valid_idx - f_idx
            if max_gap > 0 and gap > max_gap:
                continue

            mask_out[f_idx] = MASK[future_valid_idx].clone()

        return (mask_out, bbox_out)

import torch

class SAM3_MaskBboxForwardFillLimit:
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "mask": ("MASK",),
                "max_fill_frames": ("INT", {"default": 10, "min": 1, "max": 100, "step": 1}),
            },
        }

    RETURN_TYPES = ("MASK",)
    RETURN_NAMES = ("filled_mask",)
    FUNCTION = "forward_fill"
    CATEGORY = "video/mask"

    def is_mask_empty(self, m: torch.Tensor) -> bool:
        return torch.max(m).item() < 1e-6


    def forward_fill(self, mask: torch.Tensor,  max_fill_frames: int):
        filled_masks = []
        last_valid_mask = None
        last_valid_bbox = None
        # 记录距离上一个有效帧已经过去了多少帧
        gap_count = 0

        num_frames = mask.shape[0]

        for i in range(num_frames):
            current_mask = mask[i]

            mask_empty = self.is_mask_empty(current_mask)

            if mask_empty:
                # 当前帧为空
                gap_count += 1
                # 有有效缓存，并且间隔没有超过上限，才填充
                if last_valid_mask is not None and gap_count <= max_fill_frames:
                    filled_masks.append(last_valid_mask.clone())
                else:
                    # 超过最大补帧数 / 没有历史有效帧，原样保留空
                    filled_masks.append(current_mask.clone())
            else:
                # 当前帧有效，更新缓存，重置间隔计数
                last_valid_mask = current_mask.clone()
                gap_count = 0
                filled_masks.append(current_mask.clone())

        out_mask = _om.guarded_stack(filled_masks, dim=0)
        return (out_mask,)


import torch

class FrameResamplePad:
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "images": ("IMAGE",),
                "source_fps": ("FLOAT", {"default": 30.0, "min": 1.0, "max": 120.0}),
                "target_fps": ("FLOAT", {"default": 24.0, "min": 1.0, "max": 120.0}),
            },
            "optional": {
                "masks": ("MASK",),
                "target_total_frames": ("INT", {"default": 0, "min": 0, "max": 99999}),
            },
        }
    RETURN_TYPES = ("IMAGE", "MASK")
    RETURN_NAMES = ("images", "masks")
    FUNCTION = "resample_and_pad"
    CATEGORY = "image/sequence"

    def resample_and_pad(self, images, source_fps, target_fps, masks=None, target_total_frames=0):
        b_img, h_img, w_img, c_img = images.shape
        if masks is not None:
            b_mask, h_mask, w_mask = masks.shape
            assert b_img == b_mask, "image和mask帧数必须一致"

        duration = float(b_img) / source_fps
        new_len_float = duration * target_fps
        new_len = round(new_len_float)
        if new_len < 1:
            new_len = 1

        src_timestamps = torch.arange(b_img, dtype=torch.float32) / source_fps
        # 替代 linspace(0, duration, new_len, endpoint=False)
        step = duration / new_len
        dst_timestamps = torch.arange(0.0, duration, step, dtype=torch.float32)

        indices = torch.argmin(torch.abs(src_timestamps.unsqueeze(0) - dst_timestamps.unsqueeze(1)), dim=1)

        resampled_imgs = images[indices]
        resampled_masks = masks[indices] if masks is not None else None

        if target_total_frames <= 0:
            out_imgs = resampled_imgs
            out_masks = resampled_masks
        else:
            b_new = resampled_imgs.shape[0]
            if b_new >= target_total_frames:
                out_imgs = resampled_imgs[:target_total_frames]
                out_masks = resampled_masks[:target_total_frames] if resampled_masks is not None else None
            else:
                pad_count = target_total_frames - b_new
                last_img = resampled_imgs[-1:].clone()
                pad_imgs = last_img.repeat(pad_count, 1, 1, 1)
                out_imgs = _om.guarded_cat([resampled_imgs, pad_imgs], dim=0)

                if resampled_masks is not None:
                    last_mask = resampled_masks[-1:].clone()
                    pad_masks = last_mask.repeat(pad_count, 1, 1)
                    out_masks = _om.guarded_cat([resampled_masks, pad_masks], dim=0)
                else:
                    out_masks = None

        return (out_imgs, out_masks)

import torch.nn.functional as F

class ResizeLongestIfOver:
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "images": ("IMAGE",),
                "max_longer": ("INT", {"default": 1536, "min": 64, "max": 8192}),
                "interp_mode": (["bilinear", "bicubic", "lanczos", "nearest"], {"default": "bilinear"}),
            },
            "optional": {
                "masks": ("MASK",),
            }
        }
    RETURN_TYPES = ("IMAGE", "MASK")
    RETURN_NAMES = ("images", "masks")
    FUNCTION = "run"
    CATEGORY = "image/sequence"

    def run(self, images, max_longer, interp_mode, masks=None):
        # images: [B, H, W, C]
        B, H, W, C = images.shape
        longer = max(H, W)

        if longer <= max_longer:
            # 长边不超过阈值，直接原样输出
            return (images, masks)

        # 需要缩放，保持比例
        scale = max_longer / longer
        new_H = round(H * scale)
        new_W = round(W * scale)

        # 处理图像 NHWC -> NCHW
        img_nchw = images.permute(0, 3, 1, 2)
        img_resized = _om.guarded_interpolate(
            img_nchw,
            size=(new_H, new_W),
            mode=interp_mode,
            align_corners=False
        )
        img_out = img_resized.permute(0, 2, 3, 1)

        mask_out = None
        if masks is not None:
            # mask: [B, H, W] 用最近邻，避免半透明
            mask_resized = _om.guarded_interpolate(
                masks.unsqueeze(1),
                size=(new_H, new_W),
                mode="nearest"
            )
            mask_out = mask_resized.squeeze(1)

        return (img_out, mask_out)

import os
import re
import shutil
import subprocess
import numpy as np
import torch

def get_ffmpeg_exe():
    configured = os.environ.get("IMAGEIO_FFMPEG_EXE", "").strip()
    if configured:
        executable = shutil.which(configured)
        if executable:
            return executable
        raise RuntimeError(
            "SAM3 无法执行 IMAGEIO_FFMPEG_EXE 指定的 FFmpeg。"
            "请设置为本机可执行文件，例如 IMAGEIO_FFMPEG_EXE=/opt/ffmpeg/bin/ffmpeg。"
        )
    # 1. 优先查找系统环境变量中的 ffmpeg
    sys_ffmpeg = shutil.which("ffmpeg")
    if sys_ffmpeg:
        return sys_ffmpeg
    # 2. 回退查找 ComfyUI Python 虚拟环境自带的 imageio_ffmpeg
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except (ImportError, RuntimeError) as exc:
        raise RuntimeError(
            "SAM3 需要本地 FFmpeg 解码视频。请在宿主机的 PATH 中提供 ffmpeg，"
            "或设置 IMAGEIO_FFMPEG_EXE=/opt/ffmpeg/bin/ffmpeg，"
            "也可在 ComfyUI 的 Python 环境中用本地 wheel 安装 imageio-ffmpeg。"
        ) from exc


class SafeLoadVideoFFmpegPath:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "video": ("STRING", {"default": "path/to/video.mp4", "multiline": False}),
                "force_rate": ("FLOAT", {"default": 0.0, "min": 0.0, "max": 120.0, "step": 0.1}),
                "frame_load_cap": ("INT", {"default": 0, "min": 0, "max": 100000, "step": 1}),
                "skip_first_frames": ("INT", {"default": 0, "min": 0, "max": 100000, "step": 1}),
                "select_every_nth": ("INT", {"default": 1, "min": 1, "max": 100, "step": 1}),
            }
        }

    RETURN_TYPES = ("IMAGE", "INT", "AUDIO", "VHS_VIDEOINFO")
    RETURN_NAMES = ("IMAGE", "frame_count", "audio", "video_info")
    FUNCTION = "load_video"
    CATEGORY = "Video Helper Suite 🎥🅥🅗🅢/SafeLoader"

    def load_video(self, video, force_rate, frame_load_cap, skip_first_frames, select_every_nth):
        video_path = video.strip().strip('"').strip("'")
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"找不到视频文件: {video_path}")

        ffmpeg_exe = get_ffmpeg_exe()

        # 1. 仅使用 ffmpeg -i 探测视频分辨率、帧率及是否存在音轨（不再需要 ffprobe）
        probe_cmd = [ffmpeg_exe, "-i", video_path]
        probe_res = subprocess.run(probe_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="ignore")
        info_text = probe_res.stderr

        # 提取分辨率 (例如: 1920x1080)
        res_match = re.search(r"Stream #.*Video:.*?\b(\d{2,5})x(\d{2,5})\b", info_text)
        if not res_match:
            raise RuntimeError(f"未能从视频中解析出有效画面尺寸，FFmpeg 输出:\n{info_text}")
        width, height = int(res_match.group(1)), int(res_match.group(2))

        # 提取原始帧率 (例如: 30 fps 或 29.97 fps)
        fps_match = re.search(r"Stream #.*Video:.*?(\d+(?:\.\d+)?)\s*fps", info_text)
        orig_fps = float(fps_match.group(1)) if fps_match else 30.0
        target_fps = force_rate if force_rate > 0 else orig_fps

        # 检测是否存在音轨 (Stream #0:1: Audio: ...)
        has_audio = bool(re.search(r"Stream #.*Audio:", info_text))

        # 2. 构建 FFmpeg 视频解码命令
        # vf_filters = []
        # if force_rate > 0:
        #     vf_filters.append(f"fps={force_rate}")
        # if select_every_nth > 1:
        #     vf_filters.append(f"select='not(mod(n\\,{select_every_nth}))'")
        #     vf_filters.append("setpts=N/FRAME_RATE/TB")

        # 2. 构建 FFmpeg 视频解码命令（强制 CFR 恒定帧率，防止 VFR 卡顿视频时间轴坍缩）
        vf_filters = [f"fps={target_fps}"]
        if select_every_nth > 1:
            vf_filters.append(f"select='not(mod(n\\,{select_every_nth}))'")
            vf_filters.append("setpts=N/FRAME_RATE/TB")

        ffmpeg_v_cmd = [ffmpeg_exe, "-v", "error", "-i", video_path, "-vf", ",".join(vf_filters)]
        ffmpeg_v_cmd.extend(["-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
        
        # ffmpeg_v_cmd = [ffmpeg_exe, "-v", "error", "-i", video_path]
        # if vf_filters:
        #     ffmpeg_v_cmd.extend(["-vf", ",".join(vf_filters)])
        # ffmpeg_v_cmd.extend(["-f", "rawvideo", "-pix_fmt", "rgb24", "-"])

        v_proc = subprocess.run(ffmpeg_v_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if v_proc.returncode != 0:
            raise RuntimeError(f"FFmpeg 视频解码失败: {v_proc.stderr.decode('utf-8', errors='ignore')}")

        raw_bytes = v_proc.stdout
        frame_size = width * height * 3
        total_decoded_frames = len(raw_bytes) // frame_size

        if total_decoded_frames == 0:
            raise RuntimeError("未能从视频中解码出任何图像帧")

        frames_np = np.frombuffer(raw_bytes[:total_decoded_frames * frame_size], dtype=np.uint8)
        frames_np = frames_np.reshape((total_decoded_frames, height, width, 3))

        if skip_first_frames > 0:
            frames_np = frames_np[skip_first_frames:]
        if frame_load_cap > 0:
            frames_np = frames_np[:frame_load_cap]

        final_frame_count = len(frames_np)
        if final_frame_count == 0:
            raise RuntimeError("裁剪后的帧数为 0，请检查 skip_first_frames 设置")

        images_tensor = torch.from_numpy(frames_np.copy()).float() / 255.0
        actual_duration = final_frame_count / target_fps

        # 3. 安全提取音轨（无音轨时自动生成等长静音，绝不报错）
        sample_rate = 44100
        if has_audio:
            try:
                ffmpeg_a_cmd = [
                    ffmpeg_exe, "-v", "error", "-i", video_path,
                    "-vn", "-ac", "2", "-ar", str(sample_rate),
                    "-f", "f32le", "-"
                ]
                a_proc = subprocess.run(ffmpeg_a_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                if a_proc.returncode == 0 and len(a_proc.stdout) > 0:
                    audio_np = np.frombuffer(a_proc.stdout, dtype=np.float32).copy()
                    num_samples = len(audio_np) // 2
                    audio_tensor = torch.from_numpy(audio_np[:num_samples * 2].reshape(num_samples, 2).T).unsqueeze(0)
                else:
                    audio_tensor = self._create_silent_audio(actual_duration, sample_rate)
            except Exception:
                audio_tensor = self._create_silent_audio(actual_duration, sample_rate)
        else:
            audio_tensor = self._create_silent_audio(actual_duration, sample_rate)

        audio_dict = {"waveform": audio_tensor, "sample_rate": sample_rate}

        video_info = {
            "source_fps": orig_fps,
            "source_frame_count": total_decoded_frames,
            "source_duration": total_decoded_frames / orig_fps,
            "source_width": width,
            "source_height": height,
            "loaded_fps": target_fps,
            "loaded_frame_count": final_frame_count,
            "loaded_duration": actual_duration,
            "loaded_width": width,
            "loaded_height": height,
        }

        return (images_tensor, final_frame_count, audio_dict, video_info)

    def _create_silent_audio(self, duration_sec, sample_rate=44100):
        num_samples = max(1, int(duration_sec * sample_rate))
        return _om.guarded_zeros((1, 2, num_samples), dtype=torch.float32)


import torch

class ReverseBatch:
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "batch": ("MASK",)
            },
            "optional": {
                "image": ("IMAGE",)
            }
        }
    RETURN_TYPES = ("MASK", "IMAGE")
    FUNCTION = "reverse"
    CATEGORY = "batch"
    def reverse(self, batch, image=None):
        mask_out = torch.flip(batch, dims=[0])
        img_out = torch.flip(image, dims=[0]) if image is not None else None
        return (mask_out, img_out)




NODE_CLASS_MAPPINGS = {
    "SAM3_Mask_BBOX_Backfill_Future": SAM3_Mask_BBOX_Backfill_Future,
    "SAM3_MaskBboxForwardFillLimit": SAM3_MaskBboxForwardFillLimit,
    "FrameResamplePad": FrameResamplePad,
    "ResizeLongestIfOver": ResizeLongestIfOver,
    "SafeLoadVideoFFmpegPath": SafeLoadVideoFFmpegPath,
    "ReverseBatch": ReverseBatch

}

NODE_DISPLAY_NAME_MAPPINGS = {
    "SAM3_Mask_BBOX_Backfill_Future": "SAM3 Mask+BBOX Backfill (Future Fill Forward)",
    "SAM3_MaskBboxForwardFillLimit": "SAM3_Mask Bbox Forward Fill Limit (带最大补帧数)",
    "FrameResamplePad": "FrameResamplePad 重采样FPS(可选Mask+可选定长)",
    "ResizeLongestIfOver": "ResizeLongestIfOver 长边超过阈值才缩放",
    "SafeLoadVideoFFmpegPath": "Safe Load Video (FFmpeg Path)",
    "ReverseBatch": "Reverse Batch（帧数组反转）"



}
