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
                    "region_mask",
                    tooltip="Region mask defining where shapes can be placed (e.g., coverage area)",
                ),
                comfy_io.Mask.Input(
                    "shape_mask",
                    tooltip="Base shape mask to place multiple times",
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
                comfy_io.Mask.Output("composite_mask", tooltip="Combined mask with all placed shapes"),
                comfy_io.String.Output("metadata_json", tooltip="JSON array with position, scale, rotation for each shape"),
            ],
        )

    @classmethod
    async def execute(
        cls,
        region_mask: torch.Tensor,
        shape_mask: torch.Tensor,
        count: int,
        scale_min: float,
        scale_max: float,
        rotation_min: float,
        rotation_max: float,
        overlap_ratio: float,
        coverage_min: float,
        exclusion_tolerance: float,
        max_consecutive_fails: int,
        seed: int,
        base_mask: torch.Tensor | None = None,
        exclusion_mask: torch.Tensor | None = None,
    ) -> comfy_io.NodeOutput:
        # Convert torch tensors to numpy
        # Remove batch dimension if present
        if region_mask.dim() == 3:
            region_mask = region_mask[0]
        if shape_mask.dim() == 3:
            shape_mask = shape_mask[0]
            
        region_np = region_mask.cpu().numpy()
        shape_np = shape_mask.cpu().numpy()
        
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
            random_seed=seed,
            max_consecutive_fails=max_consecutive_fails,
            progress_callback=progress_callback,
        )
        
        # Combine with base mask if provided
        if base_np is not None:
            # Use maximum to combine masks (union operation)
            composite_mask = np.maximum(composite_mask, base_np)
        
        # Convert result back to torch
        result_mask = numpy_to_torch_mask(composite_mask)
        
        # Convert metadata to JSON
        metadata_json = json.dumps(placements, indent=2)
        
        # Return final output
        return comfy_io.NodeOutput(result_mask, metadata_json)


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
        ]
