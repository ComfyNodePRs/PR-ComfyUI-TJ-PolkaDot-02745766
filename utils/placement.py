"""Multi-shape placement algorithms with overlap control"""

import numpy as np
from typing import List, Tuple, Optional, Dict
from dataclasses import dataclass
from .shapes import create_shape
from .masking import rotate_mask, calculate_overlap_at_position, place_mask_on_canvas


@dataclass
class PlacedShape:
    """Information about a placed shape"""
    position: Tuple[int, int]  # (x, y) center position
    mask: np.ndarray  # The actual mask
    rotation: float  # Rotation angle in degrees
    size: int  # Size of the shape


class MultiShapePlacement:
    """Handles placement of multiple shapes with overlap control"""

    def __init__(
        self,
        canvas_width: int,
        canvas_height: int,
        shape_type: str,
        shape_count: int,
        size_min: int,
        size_max: int,
        rotation_min: float = 0.0,
        rotation_max: float = 0.0,
        overlap_tolerance: float = 0.1,
        pattern: str = "random",
        spacing: int = 10,
        feather: int = 0,
        random_seed: int = 0,
        max_attempts_per_shape: int = 100,
        scale: float = 0.8,
    ):
        self.canvas_width = canvas_width
        self.canvas_height = canvas_height
        self.shape_type = shape_type
        self.shape_count = shape_count
        self.size_min = size_min
        self.size_max = size_max
        self.rotation_min = rotation_min
        self.rotation_max = rotation_max
        self.overlap_tolerance = overlap_tolerance
        self.pattern = pattern
        self.spacing = spacing
        self.feather = feather
        self.scale = scale
        self.max_attempts = max_attempts_per_shape

        # Set random seed
        self.rng = np.random.RandomState(random_seed)

        # Canvas to track placed masks
        self.canvas = np.zeros((canvas_height, canvas_width), dtype=np.float32)

        # List of placed shapes
        self.placed_shapes: List[PlacedShape] = []

    def generate_candidate_positions(self, count: int) -> List[Tuple[int, int]]:
        """
        Generate candidate positions based on pattern

        Args:
            count: Number of positions to generate

        Returns:
            List of (x, y) positions
        """
        if self.pattern == "random":
            return self._random_positions(count)
        elif self.pattern == "grid":
            return self._grid_positions(count)
        elif self.pattern == "scattered":
            return self._scattered_positions(count)
        else:
            raise ValueError(f"Unknown pattern: {self.pattern}")

    def _random_positions(self, count: int) -> List[Tuple[int, int]]:
        """Generate completely random positions"""
        positions = []
        for _ in range(count * 10):  # Generate extra candidates
            x = self.rng.randint(0, self.canvas_width)
            y = self.rng.randint(0, self.canvas_height)
            positions.append((x, y))
        return positions

    def _grid_positions(self, count: int) -> List[Tuple[int, int]]:
        """Generate grid-based positions with some randomness"""
        # Calculate grid dimensions
        cols = int(np.ceil(np.sqrt(count * self.canvas_width / self.canvas_height)))
        rows = int(np.ceil(count / cols))

        cell_width = self.canvas_width / cols
        cell_height = self.canvas_height / rows

        positions = []
        for row in range(rows):
            for col in range(cols):
                if len(positions) >= count:
                    break

                # Center of cell with random offset
                center_x = (col + 0.5) * cell_width
                center_y = (row + 0.5) * cell_height

                # Add random offset (up to 30% of cell size)
                offset_x = self.rng.uniform(-cell_width * 0.3, cell_width * 0.3)
                offset_y = self.rng.uniform(-cell_height * 0.3, cell_height * 0.3)

                x = int(np.clip(center_x + offset_x, 0, self.canvas_width - 1))
                y = int(np.clip(center_y + offset_y, 0, self.canvas_height - 1))

                positions.append((x, y))

        return positions

    def _scattered_positions(self, count: int) -> List[Tuple[int, int]]:
        """Generate positions using Poisson disk sampling for even distribution"""
        # Simplified Poisson disk sampling
        positions = []
        min_distance = self.spacing

        # Start with random position
        x = self.rng.randint(0, self.canvas_width)
        y = self.rng.randint(0, self.canvas_height)
        positions.append((x, y))

        # Try to add more points
        for _ in range(count * 100):  # Multiple attempts
            if len(positions) >= count:
                break

            # Pick random existing point
            base_idx = self.rng.randint(0, len(positions))
            base_x, base_y = positions[base_idx]

            # Generate candidate around it
            angle = self.rng.uniform(0, 2 * np.pi)
            distance = self.rng.uniform(min_distance, min_distance * 3)

            new_x = int(base_x + distance * np.cos(angle))
            new_y = int(base_y + distance * np.sin(angle))

            # Check if in bounds
            if 0 <= new_x < self.canvas_width and 0 <= new_y < self.canvas_height:
                # Check distance to all existing points
                too_close = False
                for px, py in positions:
                    dist = np.sqrt((new_x - px) ** 2 + (new_y - py) ** 2)
                    if dist < min_distance:
                        too_close = True
                        break

                if not too_close:
                    positions.append((new_x, new_y))

        return positions

    def create_and_rotate_shape(self, size: int) -> Tuple[np.ndarray, float]:
        """
        Create a shape and rotate it

        Args:
            size: Size of the shape

        Returns:
            Tuple of (rotated_mask, rotation_angle)
        """
        # Create base shape
        mask = create_shape(
            self.shape_type,
            size,
            scale=self.scale,
            feather=self.feather
        )

        # Random rotation
        rotation = self.rng.uniform(self.rotation_min, self.rotation_max)

        if abs(rotation) > 0.01:  # Only rotate if significant
            mask, _ = rotate_mask(mask, rotation, expand=False)

        return mask, rotation

    def try_place_shape(
        self,
        mask: np.ndarray,
        position: Tuple[int, int]
    ) -> bool:
        """
        Try to place a shape at position, checking overlap

        Args:
            mask: Shape mask to place
            position: (x, y) position

        Returns:
            True if successfully placed (within overlap tolerance)
        """
        # Calculate overlap
        overlap = calculate_overlap_at_position(
            mask,
            self.canvas,
            position,
            threshold=0.5
        )

        # Check if within tolerance
        if overlap <= self.overlap_tolerance:
            # Place it
            self.canvas = place_mask_on_canvas(
                mask,
                self.canvas,
                position,
                blend_mode="max"
            )
            return True

        return False

    def place_shapes(self) -> Tuple[np.ndarray, List[PlacedShape]]:
        """
        Place all shapes on canvas

        Returns:
            Tuple of (final_canvas, placed_shapes_list)
        """
        # Generate candidate positions
        candidates = self.generate_candidate_positions(self.shape_count * 10)

        placed_count = 0
        candidate_idx = 0

        while placed_count < self.shape_count and candidate_idx < len(candidates):
            # Random size for this shape
            size = self.rng.randint(self.size_min, self.size_max + 1)

            # Create and rotate shape
            mask, rotation = self.create_and_rotate_shape(size)

            # Try to place at candidates
            attempts = 0
            placed = False

            while attempts < self.max_attempts and candidate_idx < len(candidates):
                position = candidates[candidate_idx]
                candidate_idx += 1
                attempts += 1

                if self.try_place_shape(mask, position):
                    # Successfully placed
                    self.placed_shapes.append(PlacedShape(
                        position=position,
                        mask=mask,
                        rotation=rotation,
                        size=size
                    ))
                    placed_count += 1
                    placed = True
                    break

            if not placed:
                # Couldn't place this shape, try next
                continue

        return self.canvas, self.placed_shapes


def create_multi_shape_mask(
    width: int,
    height: int,
    shape_type: str,
    count: int,
    size_min: int,
    size_max: int,
    rotation_min: float = 0.0,
    rotation_max: float = 0.0,
    overlap_tolerance: float = 0.1,
    pattern: str = "random",
    spacing: int = 10,
    feather: int = 0,
    random_seed: int = 0,
    scale: float = 0.8,
) -> Tuple[np.ndarray, int]:
    """
    Create a mask with multiple shapes

    Args:
        width: Canvas width
        height: Canvas height
        shape_type: Type of shape ("circle", "heart", "star", "diamond")
        count: Desired number of shapes
        size_min: Minimum shape size
        size_max: Maximum shape size
        rotation_min: Minimum rotation angle in degrees
        rotation_max: Maximum rotation angle in degrees
        overlap_tolerance: Overlap tolerance (0.0-1.0)
        pattern: Placement pattern ("random", "grid", "scattered")
        spacing: Minimum spacing between shapes
        feather: Edge feathering amount
        random_seed: Random seed for reproducibility
        scale: Shape scale within its bounding box (0.0-1.0)

    Returns:
        Tuple of (final_mask, actual_count_placed)
    """
    placer = MultiShapePlacement(
        canvas_width=width,
        canvas_height=height,
        shape_type=shape_type,
        shape_count=count,
        size_min=size_min,
        size_max=size_max,
        rotation_min=rotation_min,
        rotation_max=rotation_max,
        overlap_tolerance=overlap_tolerance,
        pattern=pattern,
        spacing=spacing,
        feather=feather,
        random_seed=random_seed,
        scale=scale,
    )

    canvas, placed_shapes = placer.place_shapes()

    return canvas, len(placed_shapes)
