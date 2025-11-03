"""Test ignore_region_mask feature"""
import numpy as np
from utils.shapes import create_circle, create_heart
from utils.placement import place_shapes_in_region
from PIL import Image


def test_with_region_mask():
    """Test normal behavior with region mask"""
    print("\n" + "="*60)
    print("TEST 1: With Region Mask (normal)")
    print("="*60)
    
    width, height = 512, 512
    
    # Create a limited region (center 300x300)
    region_mask = np.zeros((height, width), dtype=np.float32)
    region_mask[106:406, 106:406] = 1.0
    
    circle_mask = create_circle(100)
    
    composite_mask, placements = place_shapes_in_region(
        shape_mask=circle_mask,
        region_mask=region_mask,
        count=20,
        scale_min=0.08,
        scale_max=0.15,
        rotation_min=0.0,
        rotation_max=0.0,
        overlap_ratio=0.3,
        coverage_min=0.5,
        random_seed=42,
    )
    
    print(f"Result: {len(placements)} shapes placed")
    print(f"Region pixels: {np.sum(region_mask > 0.5)}")
    print(f"Placed pixels: {np.sum(composite_mask > 0.5)}")
    
    # Save result
    result_img = Image.fromarray((composite_mask * 255).astype(np.uint8))
    result_img.save("test_ignore_region_with_mask.png")
    print("Saved: test_ignore_region_with_mask.png")
    
    # Save region for reference
    region_img = Image.fromarray((region_mask * 255).astype(np.uint8))
    region_img.save("test_ignore_region_region.png")
    print("Saved: test_ignore_region_region.png")
    
    return len(placements)


def test_ignore_region_mask():
    """Test with ignore_region_mask (shapes can go anywhere)"""
    print("\n" + "="*60)
    print("TEST 2: Ignore Region Mask (full canvas)")
    print("="*60)
    
    width, height = 512, 512
    
    # Create a limited region (but will be ignored)
    region_mask = np.zeros((height, width), dtype=np.float32)
    region_mask[106:406, 106:406] = 1.0
    
    # Simulate ignore_region_mask = true
    region_mask_ignored = np.ones((height, width), dtype=np.float32)
    
    circle_mask = create_circle(100)
    
    composite_mask, placements = place_shapes_in_region(
        shape_mask=circle_mask,
        region_mask=region_mask_ignored,  # Full canvas
        count=20,
        scale_min=0.08,
        scale_max=0.15,
        rotation_min=0.0,
        rotation_max=0.0,
        overlap_ratio=0.3,
        coverage_min=0.5,
        random_seed=42,
    )
    
    print(f"Result: {len(placements)} shapes placed")
    print(f"Full canvas pixels: {np.sum(region_mask_ignored > 0.5)}")
    print(f"Placed pixels: {np.sum(composite_mask > 0.5)}")
    
    # Save result
    result_img = Image.fromarray((composite_mask * 255).astype(np.uint8))
    result_img.save("test_ignore_region_ignored.png")
    print("Saved: test_ignore_region_ignored.png")
    
    return len(placements)


def test_ignore_with_exclusion():
    """Test ignore_region_mask with exclusion_mask"""
    print("\n" + "="*60)
    print("TEST 3: Ignore Region + Exclusion Mask")
    print("="*60)
    
    width, height = 512, 512
    
    # Region mask will be ignored
    region_mask_ignored = np.ones((height, width), dtype=np.float32)
    
    # But exclusion mask is respected (center cross)
    exclusion_mask = np.zeros((height, width), dtype=np.float32)
    exclusion_mask[:, 230:282] = 1.0  # Vertical bar
    exclusion_mask[230:282, :] = 1.0  # Horizontal bar
    
    heart_mask = create_heart(100)
    
    composite_mask, placements = place_shapes_in_region(
        shape_mask=heart_mask,
        region_mask=region_mask_ignored,  # Full canvas
        count=25,
        scale_min=0.06,
        scale_max=0.12,
        rotation_min=-30.0,
        rotation_max=30.0,
        overlap_ratio=0.3,
        coverage_min=0.0,
        exclusion_mask=exclusion_mask,
        exclusion_tolerance=0.0,
        random_seed=42,
    )
    
    print(f"Result: {len(placements)} shapes placed")
    print(f"Exclusion pixels: {np.sum(exclusion_mask > 0.5)}")
    print(f"Placed pixels: {np.sum(composite_mask > 0.5)}")
    
    # Save result
    result_img = Image.fromarray((composite_mask * 255).astype(np.uint8))
    result_img.save("test_ignore_region_with_exclusion.png")
    print("Saved: test_ignore_region_with_exclusion.png")
    
    # Save exclusion mask for reference
    exclusion_img = Image.fromarray((exclusion_mask * 255).astype(np.uint8))
    exclusion_img.save("test_ignore_region_exclusion.png")
    print("Saved: test_ignore_region_exclusion.png")
    
    return len(placements)


if __name__ == "__main__":
    print("\n" + "="*60)
    print("Testing ignore_region_mask Feature")
    print("="*60)
    
    # Run tests
    count_with = test_with_region_mask()
    count_ignore = test_ignore_region_mask()
    count_exclusion = test_ignore_with_exclusion()
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    print(f"With region mask (300x300 center): {count_with}/20 shapes")
    print(f"Ignore region (full 512x512):      {count_ignore}/20 shapes")
    print(f"Ignore + exclusion (avoid cross):  {count_exclusion}/25 shapes")
    print("\nExpected behavior:")
    print("  - With region: Shapes only in center area")
    print("  - Ignore region: Shapes anywhere on canvas")
    print("  - Ignore + exclusion: Shapes anywhere except cross")
    print("="*60)
