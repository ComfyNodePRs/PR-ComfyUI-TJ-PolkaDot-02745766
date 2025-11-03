"""Test Advanced Shape Placement with Exclusion Mask"""
import numpy as np
import json
from utils.shapes import create_circle
from utils.placement import place_shapes_in_region
from PIL import Image


def create_test_masks():
    """Create test masks: region, shape, and exclusion"""
    width, height = 512, 512
    
    # Region mask: full canvas
    region_mask = np.ones((height, width), dtype=np.float32)
    
    # Shape mask: circle
    shape_mask = create_circle(100)
    
    # Exclusion mask: center cross
    exclusion_mask = np.zeros((height, width), dtype=np.float32)
    # Vertical bar
    exclusion_mask[:, 230:282] = 1.0
    # Horizontal bar
    exclusion_mask[230:282, :] = 1.0
    
    return region_mask, shape_mask, exclusion_mask


def test_exclusion_strict():
    """Test with strict exclusion (tolerance=0.0)"""
    print("\n" + "="*60)
    print("TEST 1: Strict Exclusion (tolerance=0.0)")
    print("="*60)
    
    region_mask, shape_mask, exclusion_mask = create_test_masks()
    
    composite_mask, placements = place_shapes_in_region(
        shape_mask=shape_mask,
        region_mask=region_mask,
        count=30,
        scale_min=0.3,
        scale_max=0.8,
        rotation_min=0.0,
        rotation_max=0.0,
        overlap_ratio=0.1,
        coverage_min=0.5,
        exclusion_mask=exclusion_mask,
        exclusion_tolerance=0.0,  # Strict - no intrusion allowed
        random_seed=42,
    )
    
    print(f"\nResult: {len(placements)} shapes placed")
    
    # Save result
    result_img = Image.fromarray((composite_mask * 255).astype(np.uint8))
    result_img.save("test_exclusion_strict.png")
    print("Saved: test_exclusion_strict.png")
    
    # Save exclusion mask for reference
    exclusion_img = Image.fromarray((exclusion_mask * 255).astype(np.uint8))
    exclusion_img.save("test_exclusion_mask.png")
    print("Saved: test_exclusion_mask.png")
    
    return len(placements)


def test_exclusion_lenient():
    """Test with lenient exclusion (tolerance=0.3)"""
    print("\n" + "="*60)
    print("TEST 2: Lenient Exclusion (tolerance=0.3)")
    print("="*60)
    
    region_mask, shape_mask, exclusion_mask = create_test_masks()
    
    composite_mask, placements = place_shapes_in_region(
        shape_mask=shape_mask,
        region_mask=region_mask,
        count=30,
        scale_min=0.3,
        scale_max=0.8,
        rotation_min=0.0,
        rotation_max=0.0,
        overlap_ratio=0.1,
        coverage_min=0.5,
        exclusion_mask=exclusion_mask,
        exclusion_tolerance=0.3,  # Allow 30% intrusion
        random_seed=42,
    )
    
    print(f"\nResult: {len(placements)} shapes placed")
    
    # Save result
    result_img = Image.fromarray((composite_mask * 255).astype(np.uint8))
    result_img.save("test_exclusion_lenient.png")
    print("Saved: test_exclusion_lenient.png")
    
    return len(placements)


def test_no_exclusion():
    """Test without exclusion mask for comparison"""
    print("\n" + "="*60)
    print("TEST 3: No Exclusion Mask (baseline)")
    print("="*60)
    
    region_mask, shape_mask, _ = create_test_masks()
    
    composite_mask, placements = place_shapes_in_region(
        shape_mask=shape_mask,
        region_mask=region_mask,
        count=30,
        scale_min=0.3,
        scale_max=0.8,
        rotation_min=0.0,
        rotation_max=0.0,
        overlap_ratio=0.1,
        coverage_min=0.5,
        exclusion_mask=None,  # No exclusion
        exclusion_tolerance=0.0,
        random_seed=42,
    )
    
    print(f"\nResult: {len(placements)} shapes placed")
    
    # Save result
    result_img = Image.fromarray((composite_mask * 255).astype(np.uint8))
    result_img.save("test_exclusion_none.png")
    print("Saved: test_exclusion_none.png")
    
    return len(placements)


def test_extreme_tolerance():
    """Test with very high tolerance (tolerance=0.9)"""
    print("\n" + "="*60)
    print("TEST 4: Extreme Tolerance (tolerance=0.9)")
    print("="*60)
    
    region_mask, shape_mask, exclusion_mask = create_test_masks()
    
    composite_mask, placements = place_shapes_in_region(
        shape_mask=shape_mask,
        region_mask=region_mask,
        count=30,
        scale_min=0.3,
        scale_max=0.8,
        rotation_min=0.0,
        rotation_max=0.0,
        overlap_ratio=0.1,
        coverage_min=0.5,
        exclusion_mask=exclusion_mask,
        exclusion_tolerance=0.9,  # Almost ignore exclusion
        random_seed=42,
    )
    
    print(f"\nResult: {len(placements)} shapes placed")
    
    # Save result
    result_img = Image.fromarray((composite_mask * 255).astype(np.uint8))
    result_img.save("test_exclusion_extreme.png")
    print("Saved: test_exclusion_extreme.png")
    
    return len(placements)


if __name__ == "__main__":
    print("\n" + "="*60)
    print("Testing Exclusion Mask Feature")
    print("="*60)
    
    # Run all tests
    count_baseline = test_no_exclusion()
    count_strict = test_exclusion_strict()
    count_lenient = test_exclusion_lenient()
    count_extreme = test_extreme_tolerance()
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    print(f"No Exclusion (baseline):  {count_baseline}/30 shapes")
    print(f"Strict (tolerance=0.0):   {count_strict}/30 shapes")
    print(f"Lenient (tolerance=0.3):  {count_lenient}/30 shapes")
    print(f"Extreme (tolerance=0.9):  {count_extreme}/30 shapes")
    print("\nExpected behavior:")
    print("  - Baseline should place most shapes")
    print("  - Strict should place fewer (avoiding center cross)")
    print("  - Lenient should place more than strict")
    print("  - Extreme should be close to baseline")
    print("="*60)
