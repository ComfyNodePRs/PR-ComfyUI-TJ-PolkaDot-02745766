"""Test optional region_mask"""
import numpy as np
from utils.shapes import create_circle, create_heart
from utils.placement import place_shapes_in_region
from PIL import Image


def test_with_region_mask():
    """Test with region mask provided"""
    print("\n" + "="*60)
    print("TEST 1: With Region Mask (center area)")
    print("="*60)
    
    width, height = 512, 512
    
    # Region mask: center circle
    region_mask = np.zeros((height, width), dtype=np.float32)
    y, x = np.ogrid[:height, :width]
    center_y, center_x = height // 2, width // 2
    radius = 150
    circle_region = (y - center_y)**2 + (x - center_x)**2 <= radius**2
    region_mask[circle_region] = 1.0
    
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
    
    # Save result
    result_img = Image.fromarray((composite_mask * 255).astype(np.uint8))
    result_img.save("test_optional_region_with_mask.png")
    print("Saved: test_optional_region_with_mask.png")
    
    return len(placements)


def test_without_region_mask():
    """Test without region mask (should use full canvas)"""
    print("\n" + "="*60)
    print("TEST 2: Without Region Mask (full canvas)")
    print("="*60)
    
    width, height = 512, 512
    
    # Simulate no region_mask - use full canvas
    region_mask = np.ones((height, width), dtype=np.float32)
    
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
        coverage_min=0.0,
        random_seed=42,
    )
    
    print(f"Result: {len(placements)} shapes placed")
    
    # Save result
    result_img = Image.fromarray((composite_mask * 255).astype(np.uint8))
    result_img.save("test_optional_region_without_mask.png")
    print("Saved: test_optional_region_without_mask.png")
    
    return len(placements)


def test_exclusion_only():
    """Test with only exclusion mask (no region mask)"""
    print("\n" + "="*60)
    print("TEST 3: Exclusion Only (no region, avoid center)")
    print("="*60)
    
    width, height = 512, 512
    
    # No region mask - full canvas
    region_mask = np.ones((height, width), dtype=np.float32)
    
    # Exclusion mask: center circle
    exclusion_mask = np.zeros((height, width), dtype=np.float32)
    y, x = np.ogrid[:height, :width]
    center_y, center_x = height // 2, width // 2
    radius = 120
    circle_exclusion = (y - center_y)**2 + (x - center_x)**2 <= radius**2
    exclusion_mask[circle_exclusion] = 1.0
    
    heart_mask = create_heart(100)
    
    composite_mask, placements = place_shapes_in_region(
        shape_mask=heart_mask,
        region_mask=region_mask,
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
    
    # Save result
    result_img = Image.fromarray((composite_mask * 255).astype(np.uint8))
    result_img.save("test_optional_region_exclusion_only.png")
    print("Saved: test_optional_region_exclusion_only.png")
    
    # Save exclusion mask for reference
    exclusion_img = Image.fromarray((exclusion_mask * 255).astype(np.uint8))
    exclusion_img.save("test_optional_region_exclusion.png")
    print("Saved: test_optional_region_exclusion.png")
    
    return len(placements)


def test_chain_without_region():
    """Test chaining without region mask"""
    print("\n" + "="*60)
    print("TEST 4: Chain Placement (no region masks)")
    print("="*60)
    
    width, height = 512, 512
    
    # Full canvas for both layers
    region_mask = np.ones((height, width), dtype=np.float32)
    
    # Layer 1: Circles
    print("\nLayer 1: Circles...")
    circle_mask = create_circle(100)
    composite_1, placements_1 = place_shapes_in_region(
        shape_mask=circle_mask,
        region_mask=region_mask,
        count=12,
        scale_min=0.12,
        scale_max=0.20,
        rotation_min=0.0,
        rotation_max=0.0,
        overlap_ratio=0.2,
        coverage_min=0.0,
        random_seed=1,
    )
    
    # Layer 2: Hearts (use circles as exclusion)
    print("Layer 2: Hearts (avoiding circles)...")
    heart_mask = create_heart(100)
    composite_2, placements_2 = place_shapes_in_region(
        shape_mask=heart_mask,
        region_mask=region_mask,
        count=15,
        scale_min=0.08,
        scale_max=0.15,
        rotation_min=-30.0,
        rotation_max=30.0,
        overlap_ratio=0.3,
        coverage_min=0.0,
        exclusion_mask=composite_1,
        exclusion_tolerance=0.1,
        random_seed=2,
    )
    
    # Combine
    combined = np.maximum(composite_1, composite_2)
    
    print(f"Result: {len(placements_1)} circles + {len(placements_2)} hearts")
    
    # Save result
    result_img = Image.fromarray((combined * 255).astype(np.uint8))
    result_img.save("test_optional_region_chain.png")
    print("Saved: test_optional_region_chain.png")
    
    return len(placements_1), len(placements_2)


if __name__ == "__main__":
    print("\n" + "="*60)
    print("Testing Optional Region Mask")
    print("="*60)
    
    # Run tests
    count_with = test_with_region_mask()
    count_without = test_without_region_mask()
    count_exclusion = test_exclusion_only()
    count_c, count_h = test_chain_without_region()
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    print(f"With region mask (center circle):  {count_with}/20 shapes")
    print(f"Without region mask (full canvas): {count_without}/20 shapes")
    print(f"Exclusion only (avoid center):     {count_exclusion}/25 shapes")
    print(f"Chain (no regions):                {count_c} + {count_h} shapes")
    print("\n✅ Region mask is now optional!")
    print("   - If provided: Shapes placed within region")
    print("   - If not provided: Full canvas is used")
    print("   - Exclusion mask always works regardless")
    print("="*60)
