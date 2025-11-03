"""ComfyUI v3 Node definitions for PolkaDot Collage"""

from inspect import cleandoc
from typing_extensions import override
import torch
import numpy as np
import json
from PIL import Image

from comfy_api.latest import ComfyExtension, io as comfy_io

from .utils.shapes import create_shape
from .utils.masking import (
    rotate_mask,
    mask_intersection,
    numpy_to_torch_mask,
    torch_to_numpy_mask,
)
from .utils.placement import create_multi_shape_mask, place_shapes_in_region


class ShapeMaskGeneratorNode(comfy_io.ComfyNode):
    """
    Generate a single shape mask at 1024x1024 resolution.
    Output is a mask that can be used for collage composition.
    """

    @classmethod
    def define_schema(cls) -> comfy_io.Schema:
        return comfy_io.Schema(
            node_id="PolkaDot_ShapeMaskGenerator",
            display_name="Shape Mask Generator",
            category="TJ_PolkaDot",
            description=cleandoc(cls.__doc__ or ""),
            inputs=[
                comfy_io.Combo.Input(
                    "shape_type",
                    options=["circle", "heart", "star", "diamond", "square", "hexagon", "triangle", "cross", "moon", "flower"],
                    default="circle",
                ),
                comfy_io.Float.Input(
                    "scale",
                    default=0.8,
                    min=0.1,
                    max=1.0,
                    step=0.01,
                    tooltip="Size of the shape relative to canvas",
                ),
                comfy_io.Int.Input(
                    "position_x",
                    default=512,
                    min=0,
                    max=1024,
                    tooltip="X position of shape center",
                ),
                comfy_io.Int.Input(
                    "position_y",
                    default=512,
                    min=0,
                    max=1024,
                    tooltip="Y position of shape center",
                ),
                comfy_io.Float.Input(
                    "rotation",
                    default=0.0,
                    min=-180.0,
                    max=180.0,
                    step=1.0,
                    tooltip="Rotation angle in degrees",
                ),
                comfy_io.Int.Input(
                    "feather",
                    default=0,
                    min=0,
                    max=50,
                    tooltip="Edge blur amount in pixels",
                ),
            ],
            outputs=[comfy_io.Mask.Output()],
        )

    @classmethod
    async def execute(
        cls,
        shape_type: str,
        scale: float,
        position_x: int,
        position_y: int,
        rotation: float,
        feather: int,
    ) -> comfy_io.NodeOutput:
        # Fixed size: 1024x1024
        width = 1024
        height = 1024

        # Create shape at center
        size = 1024
        mask = create_shape(shape_type, size, scale=scale, feather=feather)

        # Rotate if needed
        if abs(rotation) > 0.01:
            mask, _ = rotate_mask(mask, rotation, expand=False)

        # Create canvas and place shape
        canvas = np.zeros((height, width), dtype=np.float32)

        # Calculate placement region
        h, w = mask.shape
        y_start = max(0, position_y - h // 2)
        y_end = min(height, position_y + (h - h // 2))
        x_start = max(0, position_x - w // 2)
        x_end = min(width, position_x + (w - w // 2))

        # Calculate mask region
        mask_y_start = max(0, h // 2 - position_y)
        mask_y_end = mask_y_start + (y_end - y_start)
        mask_x_start = max(0, w // 2 - position_x)
        mask_x_end = mask_x_start + (x_end - x_start)

        # Place mask
        canvas[y_start:y_end, x_start:x_end] = mask[
            mask_y_start:mask_y_end, mask_x_start:mask_x_end
        ]

        # Convert to torch tensor
        result = numpy_to_torch_mask(canvas)

        return comfy_io.NodeOutput(result)


class MultiShapeMaskGeneratorNode(comfy_io.ComfyNode):
    """
    Generate multiple shapes with automatic placement, overlap control, and rotation.
    Creates a polka dot pattern with configurable density and randomness.
    """

    @classmethod
    def define_schema(cls) -> comfy_io.Schema:
        return comfy_io.Schema(
            node_id="PolkaDot_MultiShapeMaskGenerator",
            display_name="Multi-Shape Mask Generator",
            category="TJ_PolkaDot",
            description=cleandoc(cls.__doc__ or ""),
            inputs=[
                comfy_io.Int.Input(
                    "width",
                    default=512,
                    min=64,
                    max=2048,
                    step=8,
                    tooltip="Width of the mask",
                ),
                comfy_io.Int.Input(
                    "height",
                    default=512,
                    min=64,
                    max=2048,
                    step=8,
                    tooltip="Height of the mask",
                ),
                comfy_io.Combo.Input(
                    "shape_type",
                    options=["circle", "heart", "star", "diamond", "square", "hexagon", "triangle", "cross", "moon", "flower"],
                    default="circle",
                ),
                comfy_io.Int.Input(
                    "count",
                    default=20,
                    min=1,
                    max=200,
                    tooltip="Desired number of shapes to place",
                ),
                comfy_io.Int.Input(
                    "size_min",
                    default=30,
                    min=10,
                    max=512,
                    tooltip="Minimum shape size",
                ),
                comfy_io.Int.Input(
                    "size_max",
                    default=80,
                    min=10,
                    max=512,
                    tooltip="Maximum shape size",
                ),
                comfy_io.Float.Input(
                    "rotation_min",
                    default=-45.0,
                    min=-180.0,
                    max=180.0,
                    step=1.0,
                    tooltip="Minimum rotation angle",
                ),
                comfy_io.Float.Input(
                    "rotation_max",
                    default=45.0,
                    min=-180.0,
                    max=180.0,
                    step=1.0,
                    tooltip="Maximum rotation angle",
                ),
                comfy_io.Float.Input(
                    "overlap_tolerance",
                    default=0.1,
                    min=0.0,
                    max=1.0,
                    step=0.01,
                    tooltip="How much overlap is allowed (0=none, 1=full)",
                ),
                comfy_io.String.Input(
                    "pattern",
                    default="random",
                    tooltip="Placement pattern: random, grid, scattered",
                ),
                comfy_io.Int.Input(
                    "spacing",
                    default=10,
                    min=0,
                    max=200,
                    tooltip="Minimum spacing between shapes (for scattered pattern)",
                ),
                comfy_io.Int.Input(
                    "feather",
                    default=0,
                    min=0,
                    max=50,
                    tooltip="Edge blur amount in pixels",
                ),
                comfy_io.Float.Input(
                    "scale",
                    default=0.8,
                    min=0.1,
                    max=1.0,
                    step=0.01,
                    tooltip="Shape scale within bounding box",
                ),
                comfy_io.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=0xFFFFFFFF,
                    control_after_generate=True,
                    tooltip="Random seed for reproducibility",
                ),
            ],
            outputs=[
                comfy_io.Mask.Output(),
            ],
        )

    @classmethod
    async def execute(
        cls,
        width: int,
        height: int,
        shape_type: str,
        count: int,
        size_min: int,
        size_max: int,
        rotation_min: float,
        rotation_max: float,
        overlap_tolerance: float,
        pattern: str,
        spacing: int,
        feather: int,
        scale: float,
        seed: int,
    ) -> comfy_io.NodeOutput:
        # Generate multi-shape mask
        mask, actual_count = create_multi_shape_mask(
            width=width,
            height=height,
            shape_type=shape_type,
            count=count,
            size_min=size_min,
            size_max=size_max,
            rotation_min=rotation_min,
            rotation_max=rotation_max,
            overlap_tolerance=overlap_tolerance,
            pattern=pattern,
            spacing=spacing,
            feather=feather,
            random_seed=seed,
            scale=scale,
        )

        # Convert to torch tensor
        result = numpy_to_torch_mask(mask)

        return comfy_io.NodeOutput(result)


class MaskIntersectionNode(comfy_io.ComfyNode):
    """
    Calculate the intersection of two masks.
    Useful for combining coverage area mask with shape mask.
    """

    @classmethod
    def define_schema(cls) -> comfy_io.Schema:
        return comfy_io.Schema(
            node_id="PolkaDot_MaskIntersection",
            display_name="Mask Intersection",
            category="TJ_PolkaDot",
            description=cleandoc(cls.__doc__ or ""),
            inputs=[
                comfy_io.Mask.Input("mask_a", tooltip="First mask"),
                comfy_io.Mask.Input("mask_b", tooltip="Second mask"),
            ],
            outputs=[comfy_io.Mask.Output()],
        )

    @classmethod
    async def execute(
        cls,
        mask_a: torch.Tensor,
        mask_b: torch.Tensor,
    ) -> comfy_io.NodeOutput:
        # Ensure both masks have batch dimension
        if mask_a.dim() == 2:
            mask_a = mask_a.unsqueeze(0)
        if mask_b.dim() == 2:
            mask_b = mask_b.unsqueeze(0)

        # Get dimensions from larger mask
        height_a, width_a = mask_a.shape[1], mask_a.shape[2]
        height_b, width_b = mask_b.shape[1], mask_b.shape[2]

        # Use the larger dimensions
        target_height = max(height_a, height_b)
        target_width = max(width_a, width_b)

        # Resize mask_a if needed
        if height_a != target_height or width_a != target_width:
            mask_a = torch.nn.functional.interpolate(
                mask_a.unsqueeze(1),
                size=(target_height, target_width),
                mode="bilinear",
                align_corners=False,
            ).squeeze(1)

        # Resize mask_b if needed
        if height_b != target_height or width_b != target_width:
            mask_b = torch.nn.functional.interpolate(
                mask_b.unsqueeze(1),
                size=(target_height, target_width),
                mode="bilinear",
                align_corners=False,
            ).squeeze(1)

        # Calculate intersection
        result = mask_intersection(mask_a, mask_b)

        return comfy_io.NodeOutput(result)


class PolkaDotCollageLayerNode(comfy_io.ComfyNode):
    """
    Create a collage layer by applying a shape mask to an image.
    Combines source image with coverage mask and shape mask to create
    the final polka dot collage effect.
    """

    @classmethod
    def define_schema(cls) -> comfy_io.Schema:
        return comfy_io.Schema(
            node_id="PolkaDot_CollageLayer",
            display_name="PolkaDot Collage Layer",
            category="TJ_PolkaDot",
            description=cleandoc(cls.__doc__ or ""),
            inputs=[
                comfy_io.Image.Input(
                    "source_image",
                    tooltip="Source image to create collage from",
                ),
                comfy_io.Mask.Input(
                    "shape_mask",
                    tooltip="Mask defining where polka dots appear",
                ),
                comfy_io.Float.Input(
                    "opacity",
                    default=1.0,
                    min=0.0,
                    max=1.0,
                    step=0.01,
                    tooltip="Opacity of the collage layer",
                ),
            ],
            outputs=[
                comfy_io.Image.Output(),
                comfy_io.Mask.Output(),
            ],
        )

    @classmethod
    async def execute(
        cls,
        source_image: torch.Tensor,
        shape_mask: torch.Tensor,
        opacity: float,
    ) -> comfy_io.NodeOutput:
        # Get dimensions
        batch_size = source_image.shape[0]
        height = source_image.shape[1]
        width = source_image.shape[2]

        # Ensure mask has correct dimensions
        if shape_mask.dim() == 2:
            shape_mask = shape_mask.unsqueeze(0)

        # Resize mask if needed
        if shape_mask.shape[1] != height or shape_mask.shape[2] != width:
            shape_mask = torch.nn.functional.interpolate(
                shape_mask.unsqueeze(1),
                size=(height, width),
                mode="bilinear",
                align_corners=False,
            ).squeeze(1)

        # Apply opacity
        shape_mask = shape_mask * opacity

        # Expand mask to match image channels
        mask_expanded = shape_mask.unsqueeze(-1).expand(-1, -1, -1, 3)

        # Apply mask to image
        result_image = source_image * mask_expanded

        return comfy_io.NodeOutput(result_image, shape_mask)


class AdvancedShapePlacementNode(comfy_io.ComfyNode):
    """
    Advanced shape placement with region control and metadata output.
    Places multiple instances of a shape mask within a region mask,
    with control over count, scale, rotation, and overlap.
    Outputs both the composite mask and JSON metadata for each placement.
    """

    @classmethod
    def define_schema(cls) -> comfy_io.Schema:
        return comfy_io.Schema(
            node_id="PolkaDot_AdvancedShapePlacement",
            display_name="Advanced Shape Placement",
            category="TJ_PolkaDot",
            description=cleandoc(cls.__doc__ or ""),
            inputs=[
                comfy_io.Mask.Input(
                    "shape_mask",
                    tooltip="Base shape mask to place multiple times",
                ),
                comfy_io.Mask.Input(
                    "region_mask",
                    optional=True,
                    tooltip="Optional region mask defining where shapes can be placed (if not provided, uses full canvas)",
                ),
                comfy_io.Mask.Input(
                    "base_mask",
                    optional=True,
                    tooltip="Optional base mask to combine with (for chaining multiple placements)",
                ),
                comfy_io.Int.Input(
                    "count",
                    default=30,
                    min=1,
                    max=200,
                    tooltip="Number of shapes to place",
                ),
                comfy_io.Float.Input(
                    "scale_min",
                    default=0.06,
                    min=0.005,
                    max=5.0,
                    step=0.005,
                    tooltip="Minimum scale factor",
                ),
                comfy_io.Float.Input(
                    "scale_max",
                    default=0.15,
                    min=0.005,
                    max=5.0,
                    step=0.005,
                    tooltip="Maximum scale factor",
                ),
                comfy_io.Float.Input(
                    "rotation_min",
                    default=-30.0,
                    min=-180.0,
                    max=180.0,
                    step=1.0,
                    tooltip="Minimum rotation angle in degrees",
                ),
                comfy_io.Float.Input(
                    "rotation_max",
                    default=30.0,
                    min=-180.0,
                    max=180.0,
                    step=1.0,
                    tooltip="Maximum rotation angle in degrees",
                ),
                comfy_io.Float.Input(
                    "overlap_ratio",
                    default=0.5,
                    min=0.0,
                    max=1.0,
                    step=0.01,
                    tooltip="Maximum overlap ratio with existing shapes (0=no overlap, 1=full overlap allowed)",
                ),
                comfy_io.Float.Input(
                    "coverage_min",
                    default=0.0,
                    min=0.0,
                    max=1.0,
                    step=0.05,
                    tooltip="Minimum coverage ratio in region mask (0.0=any overlap OK, 1.0=must be fully inside region)",
                ),
                comfy_io.Mask.Input(
                    "exclusion_mask",
                    optional=True,
                    tooltip="Optional exclusion zone mask where shapes should not be placed",
                ),
                comfy_io.Float.Input(
                    "exclusion_tolerance",
                    default=0.0,
                    min=0.0,
                    max=1.0,
                    step=0.01,
                    tooltip="Maximum allowed intrusion ratio into exclusion zones (0=strict prohibition, 1=full intrusion allowed)",
                ),
                comfy_io.Float.Input(
                    "out_of_bounds_tolerance",
                    default=0.0,
                    min=0.0,
                    max=1.0,
                    step=0.05,
                    tooltip="Maximum allowed out-of-bounds ratio (0=shapes must be fully inside canvas, 1=shapes can be completely outside)",
                ),
                comfy_io.Int.Input(
                    "max_consecutive_fails",
                    default=100,
                    min=10,
                    max=1000,
                    tooltip="Maximum consecutive failures before early termination (10-1000)",
                ),
                comfy_io.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=0xFFFFFFFF,
                    control_after_generate=True,
                    tooltip="Random seed for reproducibility",
                ),
            ],
            outputs=[
                comfy_io.Mask.Output(display_name="MASK (all)", tooltip="Combined mask with all placed shapes (includes base_mask if provided)"),
                comfy_io.Mask.Output(display_name="MASK (new)", tooltip="Only the newly added shapes (excludes base_mask)"),
                comfy_io.String.Output(display_name="JSON", tooltip="JSON array with position, scale, rotation for each shape"),
            ],
        )

    @classmethod
    async def execute(
        cls,
        shape_mask: torch.Tensor,
        count: int,
        scale_min: float,
        scale_max: float,
        rotation_min: float,
        rotation_max: float,
        overlap_ratio: float,
        coverage_min: float,
        exclusion_tolerance: float,
        out_of_bounds_tolerance: float,
        max_consecutive_fails: int,
        seed: int,
        region_mask: torch.Tensor | None = None,
        base_mask: torch.Tensor | None = None,
        exclusion_mask: torch.Tensor | None = None,
    ) -> comfy_io.NodeOutput:
        # Convert shape mask to numpy
        # Remove batch dimension if present
        if shape_mask.dim() == 3:
            shape_mask = shape_mask[0]
        shape_np = shape_mask.cpu().numpy()
        
        # Determine canvas size from region_mask, exclusion_mask, or base_mask (in priority order)
        canvas_height, canvas_width = None, None
        
        if region_mask is not None:
            if region_mask.dim() == 3:
                region_mask_2d = region_mask[0]
            else:
                region_mask_2d = region_mask
            canvas_height, canvas_width = region_mask_2d.shape
        elif exclusion_mask is not None:
            if exclusion_mask.dim() == 3:
                exclusion_mask_2d = exclusion_mask[0]
            else:
                exclusion_mask_2d = exclusion_mask
            canvas_height, canvas_width = exclusion_mask_2d.shape
        elif base_mask is not None:
            if base_mask.dim() == 3:
                base_mask_2d = base_mask[0]
            else:
                base_mask_2d = base_mask
            canvas_height, canvas_width = base_mask_2d.shape
        else:
            # No masks provided - use default canvas size
            canvas_height, canvas_width = 512, 512
        
        # Convert region mask if provided, otherwise use full canvas
        if region_mask is not None:
            if region_mask.dim() == 3:
                region_mask = region_mask[0]
            region_np = region_mask.cpu().numpy()
        else:
            # No region_mask provided - use full canvas
            region_np = np.ones((canvas_height, canvas_width), dtype=np.float32)
            print(f"[AdvancedPlacement] No region mask provided - using full canvas ({canvas_height}x{canvas_width})")
        
        # Convert base mask if provided
        base_np = None
        if base_mask is not None:
            if base_mask.dim() == 3:
                base_mask = base_mask[0]
            base_np = base_mask.cpu().numpy()
        
        # Convert exclusion mask if provided
        exclusion_np = None
        if exclusion_mask is not None:
            if exclusion_mask.dim() == 3:
                exclusion_mask = exclusion_mask[0]
            exclusion_np = exclusion_mask.cpu().numpy()
        
        # Simple progress callback (no yield in sync function)
        def progress_callback(current, total):
            # This will be called but we can't yield from here
            # ComfyUI will show progress through other means
            pass
        
        # Call placement function
        composite_mask, placements = place_shapes_in_region(
            shape_mask=shape_np,
            region_mask=region_np,
            count=count,
            scale_min=scale_min,
            scale_max=scale_max,
            rotation_min=rotation_min,
            rotation_max=rotation_max,
            overlap_ratio=overlap_ratio,
            coverage_min=coverage_min,
            exclusion_mask=exclusion_np,
            exclusion_tolerance=exclusion_tolerance,
            out_of_bounds_tolerance=out_of_bounds_tolerance,
            random_seed=seed,
            max_consecutive_fails=max_consecutive_fails,
            progress_callback=progress_callback,
        )
        
        # Store the added mask (before combining with base)
        added_mask = composite_mask.copy()
        
        # Combine with base mask if provided
        if base_np is not None:
            # Use maximum to combine masks (union operation)
            composite_mask = np.maximum(composite_mask, base_np)
        
        # Convert results back to torch
        result_composite = numpy_to_torch_mask(composite_mask)
        result_added = numpy_to_torch_mask(added_mask)
        
        # Convert metadata to JSON
        metadata_json = json.dumps(placements, indent=2)
        
        # Return final output
        return comfy_io.NodeOutput(result_composite, result_added, metadata_json)


class ColoredMaskCompositorNode(comfy_io.ComfyNode):
    """
    Composite multiple colored masks onto a base image.
    Each mask can have individual RGB color and opacity settings.
    Supports various blend modes for creative effects.
    """

    @classmethod
    def define_schema(cls) -> comfy_io.Schema:
        inputs = [
            comfy_io.Image.Input(
                "base_image",
                tooltip="Base image to apply colored masks onto",
            ),
        ]
        
        # Default colors
        default_colors = [
            (255, 0, 0),      # Red
            (0, 255, 0),      # Green
            (0, 0, 255),      # Blue
        ]
        
        # Add 3 mask inputs with color and opacity controls
        for i in range(1, 4):
            # Mask input (first one required, rest optional)
            inputs.append(
                comfy_io.Mask.Input(
                    f"mask_{i}",
                    optional=(i > 1),
                    tooltip=f"Mask layer {i}",
                )
            )
            
            # RGB color inputs
            r, g, b = default_colors[i - 1]
            inputs.extend([
                comfy_io.Int.Input(
                    f"color_{i}_r",
                    default=r,
                    min=0,
                    max=255,
                    tooltip=f"Red channel for mask {i}",
                ),
                comfy_io.Int.Input(
                    f"color_{i}_g",
                    default=g,
                    min=0,
                    max=255,
                    tooltip=f"Green channel for mask {i}",
                ),
                comfy_io.Int.Input(
                    f"color_{i}_b",
                    default=b,
                    min=0,
                    max=255,
                    tooltip=f"Blue channel for mask {i}",
                ),
            ])
            
            # Opacity input
            inputs.append(
                comfy_io.Float.Input(
                    f"opacity_{i}",
                    default=1.0,
                    min=0.0,
                    max=1.0,
                    step=0.01,
                    tooltip=f"Opacity for mask {i} (0=transparent, 1=opaque)",
                )
            )
        
        # Blend mode selection
        inputs.append(
            comfy_io.Combo.Input(
                "blend_mode",
                options=["normal", "multiply", "screen", "overlay", "add"],
                default="normal",
                tooltip="Blend mode for compositing masks",
            )
        )
        
        return comfy_io.Schema(
            node_id="PolkaDot_ColoredMaskCompositor",
            display_name="Colored Mask Compositor",
            category="TJ_PolkaDot",
            description=cleandoc(cls.__doc__ or ""),
            inputs=inputs,
            outputs=[
                comfy_io.Image.Output("composite_image", tooltip="Final composited image"),
            ],
        )

    @classmethod
    async def execute(cls, base_image: torch.Tensor, blend_mode: str, **kwargs) -> comfy_io.NodeOutput:
        """Execute the colored mask compositor"""
        
        # Convert base image to numpy (B, H, W, C)
        base_np = base_image.cpu().numpy()
        
        # Handle batch dimension
        if base_np.ndim == 4:
            base_np = base_np[0]  # Take first image in batch
        
        # Ensure RGB format (H, W, 3)
        if base_np.shape[-1] != 3:
            raise ValueError(f"Base image must be RGB, got shape {base_np.shape}")
        
        height, width, channels = base_np.shape
        
        # Work in float32 [0, 1] range
        result = base_np.astype(np.float32).copy()
        
        # Process each mask layer
        for i in range(1, 4):
            mask_key = f"mask_{i}"
            
            # Skip if mask not provided
            if mask_key not in kwargs or kwargs[mask_key] is None:
                continue
            
            # Get mask
            mask = kwargs[mask_key]
            if isinstance(mask, torch.Tensor):
                mask = mask.cpu().numpy()
            
            # Remove batch dimension if present
            if mask.ndim == 3:
                mask = mask[0]
            
            # Resize mask to match image dimensions if needed
            if mask.shape != (height, width):
                from PIL import Image as PILImage
                mask_pil = PILImage.fromarray((mask * 255).astype(np.uint8))
                mask_pil = mask_pil.resize((width, height), PILImage.BILINEAR)
                mask = np.array(mask_pil).astype(np.float32) / 255.0
            
            # Get color components
            r = kwargs.get(f"color_{i}_r", 255) / 255.0
            g = kwargs.get(f"color_{i}_g", 0) / 255.0
            b = kwargs.get(f"color_{i}_b", 0) / 255.0
            color = np.array([r, g, b], dtype=np.float32)
            
            # Get opacity
            opacity = kwargs.get(f"opacity_{i}", 1.0)
            
            # Create colored layer
            colored_layer = np.zeros((height, width, 3), dtype=np.float32)
            colored_layer[:, :, 0] = color[0]
            colored_layer[:, :, 1] = color[1]
            colored_layer[:, :, 2] = color[2]
            
            # Apply mask and opacity to alpha
            alpha = mask * opacity
            alpha = np.expand_dims(alpha, axis=-1)  # (H, W, 1)
            
            # Apply blend mode
            if blend_mode == "normal":
                # Simple alpha blending
                result = result * (1.0 - alpha) + colored_layer * alpha
            
            elif blend_mode == "multiply":
                # Multiply blend
                blended = result * colored_layer
                result = result * (1.0 - alpha) + blended * alpha
            
            elif blend_mode == "screen":
                # Screen blend: 1 - (1 - a) * (1 - b)
                blended = 1.0 - (1.0 - result) * (1.0 - colored_layer)
                result = result * (1.0 - alpha) + blended * alpha
            
            elif blend_mode == "overlay":
                # Overlay blend
                mask_overlay = result < 0.5
                blended = np.where(
                    mask_overlay,
                    2.0 * result * colored_layer,
                    1.0 - 2.0 * (1.0 - result) * (1.0 - colored_layer)
                )
                result = result * (1.0 - alpha) + blended * alpha
            
            elif blend_mode == "add":
                # Additive blend (clamp to 1.0)
                blended = np.minimum(result + colored_layer, 1.0)
                result = result * (1.0 - alpha) + blended * alpha
        
        # Clamp to valid range
        result = np.clip(result, 0.0, 1.0)
        
        # Convert back to torch tensor (B, H, W, C)
        result_tensor = torch.from_numpy(result).unsqueeze(0)
        
        return comfy_io.NodeOutput(result_tensor)


class PolkaDotExtension(ComfyExtension):
    """Extension registration for PolkaDot nodes"""

    @override
    async def get_node_list(self) -> list[type[comfy_io.ComfyNode]]:
        return [
            ShapeMaskGeneratorNode,
            MultiShapeMaskGeneratorNode,
            MaskIntersectionNode,
            PolkaDotCollageLayerNode,
            AdvancedShapePlacementNode,
            ColoredMaskCompositorNode,
        ]
