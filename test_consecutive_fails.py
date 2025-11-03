"""Test max_consecutive_fails parameter"""
import numpy as np
from utils.shapes import create_circle
from utils.placement import place_shapes_in_region


def create_difficult_scenario():
    """Create a scenario where placement is difficult (small region, large shapes)"""
    width, height = 512, 512
    
    # Small region mask (only center 200x200)
    region_mask = np.zeros((height, width), dtype=np.float32)
    region_mask[156:356, 156:356] = 1.0
    
    # Large shape mask
    shape_mask = create_circle(80)
    
    return region_mask, shape_mask


def test_low_threshold():
    """Test with low max_consecutive_fails (should quit early)"""
    print("\n" + "="*60)
    print("TEST 1: Low Threshold (max_consecutive_fails=50)")
    print("="*60)
    
    region_mask, shape_mask = create_difficult_scenario()
    
    composite_mask, placements = place_shapes_in_region(
        shape_mask=shape_mask,
        region_mask=region_mask,
        count=30,
        scale_min=0.8,
        scale_max=1.2,
        rotation_min=0.0,
        rotation_max=0.0,
        overlap_ratio=0.05,  # Very strict overlap
        coverage_min=0.8,     # Must be mostly inside
        random_seed=42,
        max_consecutive_fails=50,  # Low threshold
    )
    
    print(f"\nResult: {len(placements)}/30 shapes placed")
    return len(placements)


def test_medium_threshold():
    """Test with medium max_consecutive_fails (default behavior)"""
    print("\n" + "="*60)
    print("TEST 2: Medium Threshold (max_consecutive_fails=200)")
    print("="*60)
    
    region_mask, shape_mask = create_difficult_scenario()
    
    composite_mask, placements = place_shapes_in_region(
        shape_mask=shape_mask,
        region_mask=region_mask,
        count=30,
        scale_min=0.8,
        scale_max=1.2,
        rotation_min=0.0,
        rotation_max=0.0,
        overlap_ratio=0.05,
        coverage_min=0.8,
        random_seed=42,
        max_consecutive_fails=200,  # Medium threshold
    )
    
    print(f"\nResult: {len(placements)}/30 shapes placed")
    return len(placements)


def test_high_threshold():
    """Test with high max_consecutive_fails (very persistent)"""
    print("\n" + "="*60)
    print("TEST 3: High Threshold (max_consecutive_fails=500)")
    print("="*60)
    
    region_mask, shape_mask = create_difficult_scenario()
    
    composite_mask, placements = place_shapes_in_region(
        shape_mask=shape_mask,
        region_mask=region_mask,
        count=30,
        scale_min=0.8,
        scale_max=1.2,
        rotation_min=0.0,
        rotation_max=0.0,
        overlap_ratio=0.05,
        coverage_min=0.8,
        random_seed=42,
        max_consecutive_fails=500,  # High threshold
    )
    
    print(f"\nResult: {len(placements)}/30 shapes placed")
    return len(placements)


def test_extreme_threshold():
    """Test with extreme max_consecutive_fails (almost never quit)"""
    print("\n" + "="*60)
    print("TEST 4: Extreme Threshold (max_consecutive_fails=1000)")
    print("="*60)
    
    region_mask, shape_mask = create_difficult_scenario()
    
    composite_mask, placements = place_shapes_in_region(
        shape_mask=shape_mask,
        region_mask=region_mask,
        count=30,
        scale_min=0.8,
        scale_max=1.2,
        rotation_min=0.0,
        rotation_max=0.0,
        overlap_ratio=0.05,
        coverage_min=0.8,
        random_seed=42,
        max_consecutive_fails=1000,  # Extreme threshold
    )
    
    print(f"\nResult: {len(placements)}/30 shapes placed")
    return len(placements)


if __name__ == "__main__":
    print("\n" + "="*60)
    print("Testing max_consecutive_fails Parameter")
    print("Scenario: Small region (200x200), Large shapes (80px), Strict constraints")
    print("="*60)
    
    # Run all tests
    count_low = test_low_threshold()
    count_medium = test_medium_threshold()
    count_high = test_high_threshold()
    count_extreme = test_extreme_threshold()
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    print(f"Low (50):      {count_low}/30 shapes")
    print(f"Medium (200):  {count_medium}/30 shapes")
    print(f"High (500):    {count_high}/30 shapes")
    print(f"Extreme (1000): {count_extreme}/30 shapes")
    print("\nExpected behavior:")
    print("  - Low threshold: Quit early, fewer shapes")
    print("  - Medium threshold: Balanced approach")
    print("  - High threshold: More persistent, more shapes")
    print("  - Extreme threshold: Very persistent, most shapes (but slower)")
    print("="*60)
