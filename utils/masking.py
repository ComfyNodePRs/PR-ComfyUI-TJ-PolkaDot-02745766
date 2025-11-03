"""Masking utilities for shape manipulation and composition"""

import numpy as np
from PIL import Image, ImageFilter
from typing import Tuple, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    import torch


def apply_feather(mask: np.ndarray, feather_amount: int) -> np.ndarray:
    """
    Apply Gaussian blur feathering to mask edges

    Args:
        mask: Input mask (H, W) with values 0-1
        feather_amount: Blur radius in pixels

    Returns:
        Feathered mask with same shape
    """
    if feather_amount <= 0:
        return mask

    # Convert to PIL for Gaussian blur
    mask_uint8 = (mask * 255).astype(np.uint8)
    img = Image.fromarray(mask_uint8, mode='L')
    img = img.filter(ImageFilter.GaussianBlur(radius=feather_amount))

    return np.array(img, dtype=np.float32) / 255.0


def rotate_mask(
    mask: np.ndarray,
    angle: float,
    expand: bool = True,
    fill_value: float = 0.0
) -> Tuple[np.ndarray, Tuple[int, int]]:
    """
    Rotate a mask by specified angle

    Args:
        mask: Input mask (H, W) with values 0-1
        angle: Rotation angle in degrees (positive = counter-clockwise)
        expand: If True, expand canvas to fit rotated mask
        fill_value: Value to fill empty areas

    Returns:
        Tuple of (rotated_mask, (offset_x, offset_y))
    """
    # Convert to PIL for rotation
    mask_uint8 = (mask * 255).astype(np.uint8)
    img = Image.fromarray(mask_uint8, mode='L')

    # Rotate with high-quality resampling
    rotated = img.rotate(
        angle,
        resample=Image.BICUBIC,
        expand=expand,
        fillcolor=int(fill_value * 255)
    )

    # Calculate offset if expanded
    offset_x = (rotated.width - img.width) // 2
    offset_y = (rotated.height - img.height) // 2

    result = np.array(rotated, dtype=np.float32) / 255.0
    return result, (offset_x, offset_y)


def calculate_overlap(
    mask1: np.ndarray,
    mask2: np.ndarray,
    threshold: float = 0.5
) -> float:
    """
    Calculate overlap ratio between two masks

    Args:
        mask1: First mask (H, W) with values 0-1
        mask2: Second mask (same shape as mask1)
        threshold: Threshold for considering a pixel as part of mask

    Returns:
        Overlap ratio (0.0-1.0) relative to smaller mask area
    """
    # Binarize masks
    binary1 = (mask1 > threshold).astype(np.float32)
    binary2 = (mask2 > threshold).astype(np.float32)

    # Calculate areas
    area1 = np.sum(binary1)
    area2 = np.sum(binary2)

    if area1 == 0 or area2 == 0:
        return 0.0

    # Calculate intersection
    intersection = np.sum(binary1 * binary2)

    # Normalize by smaller area
    smaller_area = min(area1, area2)
    overlap_ratio = intersection / smaller_area

    return float(overlap_ratio)


def calculate_overlap_at_position(
    mask: np.ndarray,
    canvas: np.ndarray,
    position: Tuple[int, int],
    threshold: float = 0.5
) -> float:
    """
    Calculate overlap if mask is placed at position on canvas

    Args:
        mask: Mask to place (H, W)
        canvas: Existing canvas with other masks (H, W)
        position: (x, y) position to place mask center
        threshold: Threshold for considering overlap

    Returns:
        Overlap ratio (0.0-1.0)
    """
    x, y = position
    h, w = mask.shape
    canvas_h, canvas_w = canvas.shape

    # Calculate placement bounds
    y_start = max(0, y - h // 2)
    y_end = min(canvas_h, y + (h - h // 2))
    x_start = max(0, x - w // 2)
    x_end = min(canvas_w, x + (w - w // 2))

    # Calculate mask bounds
    mask_y_start = max(0, h // 2 - y)
    mask_y_end = mask_y_start + (y_end - y_start)
    mask_x_start = max(0, w // 2 - x)
    mask_x_end = mask_x_start + (x_end - x_start)

    # Extract regions
    canvas_region = canvas[y_start:y_end, x_start:x_end]
    mask_region = mask[mask_y_start:mask_y_end, mask_x_start:mask_x_end]

    # Calculate overlap
    return calculate_overlap(mask_region, canvas_region, threshold)


def place_mask_on_canvas(
    mask: np.ndarray,
    canvas: np.ndarray,
    position: Tuple[int, int],
    blend_mode: str = "max"
) -> np.ndarray:
    """
    Place a mask on canvas at specified position

    Args:
        mask: Mask to place (H, W)
        canvas: Existing canvas (H, W)
        position: (x, y) position to place mask center
        blend_mode: How to blend ("max", "add", "replace")

    Returns:
        Updated canvas
    """
    x, y = position
    h, w = mask.shape
    canvas_h, canvas_w = canvas.shape

    # Calculate placement bounds
    y_start = max(0, y - h // 2)
    y_end = min(canvas_h, y + (h - h // 2))
    x_start = max(0, x - w // 2)
    x_end = min(canvas_w, x + (w - w // 2))

    # Calculate mask bounds
    mask_y_start = max(0, h // 2 - y)
    mask_y_end = mask_y_start + (y_end - y_start)
    mask_x_start = max(0, w // 2 - x)
    mask_x_end = mask_x_start + (x_end - x_start)

    # Extract regions
    canvas_region = canvas[y_start:y_end, x_start:x_end].copy()
    mask_region = mask[mask_y_start:mask_y_end, mask_x_start:mask_x_end]

    # Blend
    if blend_mode == "max":
        canvas_region = np.maximum(canvas_region, mask_region)
    elif blend_mode == "add":
        canvas_region = np.clip(canvas_region + mask_region, 0, 1)
    elif blend_mode == "replace":
        canvas_region = mask_region
    else:
        raise ValueError(f"Unknown blend mode: {blend_mode}")

    # Update canvas
    result = canvas.copy()
    result[y_start:y_end, x_start:x_end] = canvas_region

    return result


def mask_intersection(mask1: "torch.Tensor", mask2: "torch.Tensor") -> "torch.Tensor":
    """
    Calculate intersection of two masks (for ComfyUI)

    Args:
        mask1: First mask tensor (B, H, W) or (H, W)
        mask2: Second mask tensor (same shape as mask1)

    Returns:
        Intersection mask (same shape as inputs)
    """
    import torch
    # Element-wise multiplication gives intersection
    return torch.minimum(mask1, mask2)


def mask_union(mask1: "torch.Tensor", mask2: "torch.Tensor") -> "torch.Tensor":
    """
    Calculate union of two masks (for ComfyUI)

    Args:
        mask1: First mask tensor (B, H, W) or (H, W)
        mask2: Second mask tensor (same shape as mask1)

    Returns:
        Union mask (same shape as inputs)
    """
    import torch
    return torch.maximum(mask1, mask2)


def mask_subtract(mask1: "torch.Tensor", mask2: "torch.Tensor") -> "torch.Tensor":
    """
    Subtract mask2 from mask1 (for ComfyUI)

    Args:
        mask1: Base mask tensor (B, H, W) or (H, W)
        mask2: Mask to subtract (same shape as mask1)

    Returns:
        Subtraction result (same shape as inputs)
    """
    import torch
    result = mask1 - mask2
    return torch.clamp(result, 0, 1)


def numpy_to_torch_mask(mask: np.ndarray) -> "torch.Tensor":
    """
    Convert numpy mask to ComfyUI torch tensor format

    Args:
        mask: Numpy array (H, W) with values 0-1

    Returns:
        Torch tensor (1, H, W)
    """
    import torch
    tensor = torch.from_numpy(mask).float()
    if tensor.dim() == 2:
        tensor = tensor.unsqueeze(0)  # Add batch dimension
    return tensor


def torch_to_numpy_mask(mask: "torch.Tensor") -> np.ndarray:
    """
    Convert ComfyUI torch tensor to numpy mask

    Args:
        mask: Torch tensor (B, H, W) or (H, W)

    Returns:
        Numpy array (H, W) with values 0-1
    """
    if mask.dim() == 3:
        mask = mask[0]  # Remove batch dimension
    return mask.cpu().numpy()
