"""Multi-shape placement algorithms with overlap control"""

import numpy as np
import time
from typing import List, Tuple, Optional, Dict
from dataclasses import dataclass, asdict
from PIL import Image
try:
    from tqdm import tqdm
    TQDM_AVAILABLE = True
except ImportError:
    TQDM_AVAILABLE = False
    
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


def place_shapes_in_region(
    shape_mask: np.ndarray,
    region_mask: np.ndarray,
    count: int,
    scale_min: float = 0.5,
    scale_max: float = 1.5,
    rotation_min: float = -180.0,
    rotation_max: float = 180.0,
    overlap_ratio: float = 0.1,
    coverage_min: float = 0.5,
    exclusion_mask: Optional[np.ndarray] = None,
    exclusion_tolerance: float = 0.0,
    out_of_bounds_tolerance: float = 0.0,
    random_seed: int = 0,
    max_attempts: int = 5000,
    max_consecutive_fails: int = 100,
    progress_callback = None,  # Callback for ComfyUI progress updates
    debug_mode: bool = False,
    base_canvas: Optional[np.ndarray] = None,
) -> Tuple[np.ndarray, List[Dict]]:
    """
    Place multiple shape masks within a region mask with overlap control.
    
    Args:
        shape_mask: Base shape mask to place multiple times (2D array, 0-1 values)
        region_mask: Region mask defining valid placement area (2D array, 0-1 values)
        count: Number of shapes to place
        scale_min: Minimum scale factor for shapes
        scale_max: Maximum scale factor for shapes
        rotation_min: Minimum rotation angle in degrees
        rotation_max: Maximum rotation angle in degrees
        overlap_ratio: Maximum allowed overlap ratio with existing shapes (0-1)
        coverage_min: Minimum coverage ratio in region mask (0-1). 0.0=any overlap OK, 1.0=fully inside
        exclusion_mask: Optional mask defining exclusion zones (2D array, 0-1 values)
        exclusion_tolerance: Maximum allowed intrusion ratio into exclusion zones (0-1)
        out_of_bounds_tolerance: Maximum allowed out-of-bounds ratio (0-1). 0.0=fully inside canvas, 1.0=can be completely outside
        random_seed: Random seed for reproducibility
        max_attempts: Maximum placement attempts
        max_consecutive_fails: Maximum consecutive failures before early termination
        progress_callback: Optional callback function for progress updates (value, max_value)
        
    Returns:
        Tuple of (composite_mask, placement_metadata_list)
        - composite_mask: Combined mask with all placed shapes
        - placement_metadata_list: List of dicts with x, y, scale, rotation for each placed shape
    """
    import time
    start_time = time.time()
    
    print(f"\n[AdvancedPlacement] Starting placement...")
    print(f"  Region mask: {region_mask.shape}, valid pixels: {np.sum(region_mask > 0.5)}")
    print(f"  Shape mask: {shape_mask.shape}")
    print(f"  Target count: {count}, max_attempts: {max_attempts}")
    print(f"  Scale range: {scale_min}-{scale_max}, Rotation: {rotation_min}-{rotation_max}")
    print(f"  Overlap ratio: {overlap_ratio}, Coverage min: {coverage_min}")
    print(f"  Out-of-bounds tolerance: {out_of_bounds_tolerance}")
    print(f"  Max consecutive fails: {max_consecutive_fails}")
    if exclusion_mask is not None:
        print(f"  Exclusion mask: {exclusion_mask.shape}, exclusion pixels: {np.sum(exclusion_mask > 0.5)}, tolerance: {exclusion_tolerance}")

    
    rng = np.random.RandomState(random_seed)
    
    # Get region dimensions
    region_height, region_width = region_mask.shape
    
    # Initialize output canvas
    # If base_canvas provided, use it as starting point (includes existing shapes for overlap detection)
    if base_canvas is not None:
        canvas = base_canvas.copy()
    else:
        canvas = np.zeros_like(region_mask, dtype=np.float32)
    
    # Store placement metadata
    placements = []
    
    # Get valid positions from region mask (where mask > 0.5)
    valid_positions = np.argwhere(region_mask > 0.5)
    
    if len(valid_positions) == 0:
        print(f"[AdvancedPlacement] ERROR: No valid positions in region mask!")
        return canvas, placements
    
    # Shuffle valid_positions to break any spatial ordering bias from argwhere
    # (argwhere returns in row-major order which could cause clustering)
    rng.shuffle(valid_positions)
    
    # Create a mask to track occupied areas (for efficient valid_positions filtering)
    occupied_mask = np.zeros_like(region_mask, dtype=bool)
    
    print(f"  Valid positions: {len(valid_positions)}")
    
    placed_count = 0
    attempts = 0
    failed_reasons = {"bounds": 0, "overlap": 0, "coverage": 0}
    consecutive_fails = 0
    
    # Performance tracking
    time_resize = 0.0
    time_rotate = 0.0
    time_overlap = 0.0
    time_checks = 0.0
    time_placement = 0.0
    
    # Create progress bar if tqdm is available
    if TQDM_AVAILABLE:
        pbar = tqdm(total=count, desc="Placing shapes", unit="shape", 
                   bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}]')
    else:
        pbar = None
    
    loop_start_time = time.time()
    
    while placed_count < count and attempts < max_attempts:
        attempts += 1
        
        # Early termination check at loop start
        if consecutive_fails >= max_consecutive_fails:
            if pbar:
                pbar.close()
            print(f"  Early termination: {consecutive_fails} consecutive failures")
            break
        
        if debug_mode:
            print(f"\n[Attempt {attempts}] Placed: {placed_count}/{count}, Consecutive fails: {consecutive_fails}")
        
        # Random position from valid region
        pos_idx = rng.randint(0, len(valid_positions))
        center_y, center_x = valid_positions[pos_idx]
        
        if debug_mode:
            print(f"  Position: ({center_x}, {center_y})")
        
        # Random scale and rotation
        scale = rng.uniform(scale_min, scale_max)
        rotation = rng.uniform(rotation_min, rotation_max)
        
        if debug_mode:
            print(f"  Scale: {scale:.3f}, Rotation: {rotation:.1f}°")
        
        # Scale the shape mask
        shape_height, shape_width = shape_mask.shape
        new_height = int(shape_height * scale)
        new_width = int(shape_width * scale)
        
        if new_height < 1 or new_width < 1:
            continue
            
        # Resize shape mask using PIL (reuse same Image object for efficiency)
        t0 = time.time()
        shape_pil = Image.fromarray((shape_mask * 255).astype(np.uint8))
        scaled_pil = shape_pil.resize((new_width, new_height), Image.BILINEAR)
        scaled_mask = np.array(scaled_pil, dtype=np.float32) / 255.0
        time_resize += time.time() - t0
        
        # Rotate if needed
        if abs(rotation) > 0.01:
            t0 = time.time()
            scaled_mask, _ = rotate_mask(scaled_mask, rotation, expand=False)
            time_rotate += time.time() - t0
        
        # Get rotated dimensions
        mask_height, mask_width = scaled_mask.shape
        
        # Calculate placement bounds
        y_start = center_y - mask_height // 2
        y_end = y_start + mask_height
        x_start = center_x - mask_width // 2
        x_end = x_start + mask_width
        
        # Calculate area of shape mask
        new_mask_area = np.sum(scaled_mask > 0.5)
        if new_mask_area == 0:
            if debug_mode:
                print(f"  ❌ REJECT: Empty mask (area=0)")
            consecutive_fails += 1
            continue
        
        # Check out-of-bounds ratio
        t0 = time.time()
        # Calculate how much of the shape is outside the canvas
        y_start_clipped = max(0, y_start)
        y_end_clipped = min(region_height, y_end)
        x_start_clipped = max(0, x_start)
        x_end_clipped = min(region_width, x_end)
        
        # If completely outside, reject
        if y_start_clipped >= y_end_clipped or x_start_clipped >= x_end_clipped:
            if debug_mode:
                print(f"  ❌ REJECT: Completely out of bounds")
            failed_reasons["bounds"] += 1
            consecutive_fails += 1
            continue
        
        # Calculate in-bounds area
        mask_y_offset = y_start_clipped - y_start
        mask_y_end = mask_y_offset + (y_end_clipped - y_start_clipped)
        mask_x_offset = x_start_clipped - x_start
        mask_x_end = mask_x_offset + (x_end_clipped - x_start_clipped)
        
        clipped_mask = scaled_mask[mask_y_offset:mask_y_end, mask_x_offset:mask_x_end]
        in_bounds_area = np.sum(clipped_mask > 0.5)
        out_of_bounds_ratio = 1.0 - (in_bounds_area / new_mask_area)
        
        if debug_mode:
            print(f"  Bounds: {mask_width}x{mask_height}, Out-of-bounds: {out_of_bounds_ratio:.1%}")
        
        if out_of_bounds_ratio > out_of_bounds_tolerance:
            if debug_mode:
                print(f"  ❌ REJECT: Out-of-bounds {out_of_bounds_ratio:.1%} > {out_of_bounds_tolerance:.1%}")
            failed_reasons["bounds"] += 1
            consecutive_fails += 1
            continue
        
        # Extract the region where we want to place (clipped to canvas)
        placement_region = canvas[y_start_clipped:y_end_clipped, x_start_clipped:x_end_clipped]
        
        time_checks += time.time() - t0
        
        # Calculate overlap (only within canvas bounds)
        # Check overlap with existing shapes (including base_canvas if provided)
        t0 = time.time()
        if np.any(placement_region > 0.5):
            overlap_area = np.sum((clipped_mask > 0.5) & (placement_region > 0.5))
            overlap_ratio_actual = overlap_area / new_mask_area
            
            if debug_mode:
                print(f"  Overlap: {overlap_ratio_actual:.1%} (limit: {overlap_ratio:.1%})")
            
            # Check if overlap is acceptable
            if overlap_ratio_actual > overlap_ratio:
                if debug_mode:
                    print(f"  ❌ REJECT: Overlap {overlap_ratio_actual:.1%} > {overlap_ratio:.1%}")
                failed_reasons["overlap"] += 1
                consecutive_fails += 1
                time_overlap += time.time() - t0
                continue
        elif debug_mode:
            print(f"  Overlap: SKIP (no existing shapes in region)")
        time_overlap += time.time() - t0
        
        # Check if mostly within valid region (using clipped mask)
        region_check = region_mask[y_start_clipped:y_end_clipped, x_start_clipped:x_end_clipped]
        valid_area = np.sum((clipped_mask > 0.5) & (region_check > 0.5))
        coverage = valid_area / new_mask_area
        
        if debug_mode:
            print(f"  Coverage: {coverage:.1%} (min: {coverage_min:.1%})")
        
        if coverage < coverage_min:  # Check against configurable minimum
            if debug_mode:
                print(f"  ❌ REJECT: Coverage {coverage:.1%} < {coverage_min:.1%}")
            failed_reasons["coverage"] += 1
            consecutive_fails += 1
            continue
        
        # Check exclusion zone intrusion if exclusion mask is provided (using clipped mask)
        if exclusion_mask is not None:
            exclusion_check = exclusion_mask[y_start_clipped:y_end_clipped, x_start_clipped:x_end_clipped]
            exclusion_area = np.sum((clipped_mask > 0.5) & (exclusion_check > 0.5))
            exclusion_ratio = exclusion_area / new_mask_area
            
            if exclusion_ratio > exclusion_tolerance:
                if debug_mode:
                    print(f"  ❌ REJECT: Exclusion {exclusion_ratio:.1%} > {exclusion_tolerance:.1%}")
                if "exclusion" not in failed_reasons:
                    failed_reasons["exclusion"] = 0
                failed_reasons["exclusion"] += 1
                consecutive_fails += 1
                continue
        
        # Place the shape (using max to preserve existing shapes, clipped to canvas)
        t0 = time.time()
        canvas[y_start_clipped:y_end_clipped, x_start_clipped:x_end_clipped] = np.maximum(
            canvas[y_start_clipped:y_end_clipped, x_start_clipped:x_end_clipped],
            clipped_mask
        )
        
        # Mark occupied area (combined with placement for efficiency)
        clipped_bool = clipped_mask > 0.5
        occupied_mask[y_start_clipped:y_end_clipped, x_start_clipped:x_end_clipped] |= clipped_bool
        time_placement += time.time() - t0
        
        if debug_mode:
            print(f"  ✅ PLACED: Shape #{placed_count + 1} at ({center_x}, {center_y})")
        
        # Record metadata
        placements.append({
            'x': int(center_x),
            'y': int(center_y),
            'scale': float(scale),
            'rotation': float(rotation),
            'width': int(mask_width),
            'height': int(mask_height),
        })
        
        placed_count += 1
        consecutive_fails = 0  # Reset on success
        
        # Filter out occupied positions from valid_positions periodically
        # Do this every 10 placements or when we have many consecutive failures
        if placed_count % 10 == 0 or consecutive_fails > 20:
            # Remove positions that are now occupied
            valid_mask = ~occupied_mask & (region_mask > 0.5)
            new_valid_positions = np.argwhere(valid_mask)
            
            if len(new_valid_positions) > 0:
                # Shuffle new positions to maintain randomness
                rng.shuffle(new_valid_positions)
                valid_positions = new_valid_positions
                # print(f"    [Filter] Valid positions reduced to {len(valid_positions)}")  # Debug info
        
        # Update ComfyUI progress
        if progress_callback:
            progress_callback(placed_count, count)
        
        # Update progress bar
        if pbar:
            pbar.update(1)
            pbar.set_postfix({'attempts': attempts, 'fails': sum(failed_reasons.values())})
        
        # Progress update every 5 shapes (only if no progress bar)
        elif placed_count % 5 == 0:
            elapsed = time.time() - start_time
            print(f"  Progress: {placed_count}/{count} placed, {attempts} attempts ({elapsed:.1f}s)")
    
    # Close progress bar
    if pbar:
        pbar.close()
    
    # Final summary
    loop_elapsed = time.time() - loop_start_time
    elapsed = time.time() - start_time
    print(f"\n[AdvancedPlacement] Complete!")
    print(f"  Placed: {placed_count}/{count} shapes")
    print(f"  Total attempts: {attempts}/{max_attempts}")
    failure_report = f"  Failed reasons - Bounds: {failed_reasons['bounds']}, Overlap: {failed_reasons['overlap']}, Coverage: {failed_reasons['coverage']}"
    if "exclusion" in failed_reasons:
        failure_report += f", Exclusion: {failed_reasons['exclusion']}"
    print(failure_report)
    print(f"  Time: {elapsed:.2f}s (loop: {loop_elapsed:.2f}s)")
    print(f"  Performance breakdown:")
    print(f"    - Resize: {time_resize:.3f}s ({time_resize/loop_elapsed*100:.1f}%)")
    print(f"    - Rotate: {time_rotate:.3f}s ({time_rotate/loop_elapsed*100:.1f}%)")
    print(f"    - Bounds checks: {time_checks:.3f}s ({time_checks/loop_elapsed*100:.1f}%)")
    print(f"    - Overlap check: {time_overlap:.3f}s ({time_overlap/loop_elapsed*100:.1f}%)")
    print(f"    - Placement: {time_placement:.3f}s ({time_placement/loop_elapsed*100:.1f}%)")
    print(f"    - Other: {loop_elapsed - time_resize - time_rotate - time_checks - time_overlap - time_placement:.3f}s")
    
    if placed_count < count:
        success_rate = placed_count / count * 100
        print(f"  ⚠ Warning: Only placed {placed_count}/{count} ({success_rate:.0f}%)")
        if failed_reasons['overlap'] > failed_reasons['coverage'] * 2:
            print(f"     Suggestion: Increase overlap_ratio (current: {overlap_ratio})")
        if failed_reasons['coverage'] > failed_reasons['overlap']:
            print(f"     Suggestion: Region is small or fragmented. Use smaller shapes or fewer count.")
        if "exclusion" in failed_reasons and failed_reasons['exclusion'] > max(failed_reasons['overlap'], failed_reasons['coverage']):
            print(f"     Suggestion: Exclusion zones blocking placement. Increase exclusion_tolerance (current: {exclusion_tolerance})")
    
    return canvas, placements
