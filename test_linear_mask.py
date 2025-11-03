"""Test with linear (thin) region masks"""

import numpy as np
from PIL import Image
import json

from utils.shapes import create_shape
from utils.placement import place_shapes_in_region


def create_linear_mask(width, height, line_width=10):
    """Create a thin linear/curved mask for testing"""
    mask = np.zeros((height, width), dtype=np.float32)
    
    # Create a wavy line
    for x in range(width):
        # Sine wave
        y_center = int(height / 2 + 100 * np.sin(x / 50))
        y_start = max(0, y_center - line_width // 2)
        y_end = min(height, y_center + line_width // 2)
        mask[y_start:y_end, x] = 1.0
    
    return mask


def test_linear_placement():
    """Test placement on thin linear mask"""
    
    print("=" * 60)
    print("Testing with LINEAR (thin) region mask")
    print("=" * 60)
    
    # Create a thin linear mask
    width, height = 512, 512
    line_width = 10  # Very thin line
    region_mask = create_linear_mask(width, height, line_width)
    
    print(f"\n✓ Created linear mask: {region_mask.shape}")
    print(f"  Line width: ~{line_width}px")
    print(f"  Valid pixels: {np.sum(region_mask > 0.5)}")
    
    # Save region mask
    region_img = Image.fromarray((region_mask * 255).astype(np.uint8))
    region_img.save("test_linear_region.png")
    print(f"  Saved: test_linear_region.png")
    
    # Create a larger circle shape
    shape_size = 64
    shape_mask = create_shape("circle", shape_size, scale=0.8, feather=2)
    print(f"\n✓ Created shape mask: {shape_mask.shape}")
    
    # Test 1: Default coverage (0.5) - should FAIL on thin lines
    print("\n" + "=" * 60)
    print("TEST 1: Default coverage (0.5) - Expected to fail")
    print("=" * 60)
    
    composite1, placements1 = place_shapes_in_region(
        shape_mask=shape_mask,
        region_mask=region_mask,
        count=30,
        scale_min=0.5,
        scale_max=1.2,
        rotation_min=-45.0,
        rotation_max=45.0,
        overlap_ratio=0.2,
        coverage_min=0.5,  # Default - too strict for thin lines
        random_seed=42,
        max_attempts=3000,
    )
    
    composite_img1 = Image.fromarray((composite1 * 255).astype(np.uint8))
    composite_img1.save("test_linear_coverage50.png")
    print(f"\n✓ Saved test_linear_coverage50.png")
    
    # Test 2: Low coverage (0.1) - should SUCCEED on thin lines
    print("\n" + "=" * 60)
    print("TEST 2: Low coverage (0.1) - Expected to succeed")
    print("=" * 60)
    
    composite2, placements2 = place_shapes_in_region(
        shape_mask=shape_mask,
        region_mask=region_mask,
        count=30,
        scale_min=0.5,
        scale_max=1.2,
        rotation_min=-45.0,
        rotation_max=45.0,
        overlap_ratio=0.2,
        coverage_min=0.1,  # Low threshold - good for thin lines
        random_seed=42,
        max_attempts=3000,
    )
    
    composite_img2 = Image.fromarray((composite2 * 255).astype(np.uint8))
    composite_img2.save("test_linear_coverage10.png")
    print(f"\n✓ Saved test_linear_coverage10.png")
    
    # Save metadata
    with open("test_linear_metadata.json", "w") as f:
        json.dump(placements2, f, indent=2)
    print(f"✓ Saved test_linear_metadata.json ({len(placements2)} placements)")
    
    # Create overlay
    overlay = np.stack([region_mask, composite2, np.zeros_like(region_mask)], axis=-1)
    overlay_img = Image.fromarray((overlay * 255).astype(np.uint8))
    overlay_img.save("test_linear_overlay.png")
    print(f"✓ Saved test_linear_overlay.png")
    
    print("\n" + "=" * 60)
    print("Comparison:")
    print(f"  Coverage 0.5 (strict):  {len(placements1)}/30 placed")
    print(f"  Coverage 0.1 (lenient): {len(placements2)}/30 placed")
    print("=" * 60)


if __name__ == "__main__":
    test_linear_placement()
