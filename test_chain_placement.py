"""Test chaining multiple AdvancedShapePlacement nodes"""
import numpy as np
from utils.shapes import create_circle, create_heart, create_star
from utils.placement import place_shapes_in_region
from PIL import Image


def test_chain_placement():
    """Test placing multiple shape types in sequence"""
    print("\n" + "="*60)
    print("TEST: Chain Placement (Circle → Heart → Star)")
    print("="*60)
    
    width, height = 512, 512
    
    # Region mask: full canvas
    region_mask = np.ones((height, width), dtype=np.float32)
    
    # Step 1: Place circles
    print("\nStep 1: Placing circles...")
    circle_mask = create_circle(100)
    
    composite_mask_1, placements_1 = place_shapes_in_region(
        shape_mask=circle_mask,
        region_mask=region_mask,
        count=15,
        scale_min=0.08,
        scale_max=0.15,
        rotation_min=0.0,
        rotation_max=0.0,
        overlap_ratio=0.3,
        coverage_min=0.0,
        random_seed=42,
    )
    
    print(f"Result: {len(placements_1)} circles placed")
    
    # Save intermediate result
    result_img_1 = Image.fromarray((composite_mask_1 * 255).astype(np.uint8))
    result_img_1.save("test_chain_step1_circles.png")
    print("Saved: test_chain_step1_circles.png")
    
    # Step 2: Add hearts (using composite_mask_1 as base)
    print("\nStep 2: Adding hearts...")
    heart_mask = create_heart(100)
    
    composite_mask_2, placements_2 = place_shapes_in_region(
        shape_mask=heart_mask,
        region_mask=region_mask,
        count=15,
        scale_min=0.08,
        scale_max=0.15,
        rotation_min=-30.0,
        rotation_max=30.0,
        overlap_ratio=0.3,
        coverage_min=0.0,
        random_seed=123,
    )
    
    # Combine with previous mask
    composite_mask_2 = np.maximum(composite_mask_2, composite_mask_1)
    
    print(f"Result: {len(placements_2)} hearts placed")
    
    # Save intermediate result
    result_img_2 = Image.fromarray((composite_mask_2 * 255).astype(np.uint8))
    result_img_2.save("test_chain_step2_hearts.png")
    print("Saved: test_chain_step2_hearts.png")
    
    # Step 3: Add stars (using composite_mask_2 as base)
    print("\nStep 3: Adding stars...")
    star_mask = create_star(100)
    
    composite_mask_3, placements_3 = place_shapes_in_region(
        shape_mask=star_mask,
        region_mask=region_mask,
        count=15,
        scale_min=0.06,
        scale_max=0.12,
        rotation_min=-180.0,
        rotation_max=180.0,
        overlap_ratio=0.3,
        coverage_min=0.0,
        random_seed=456,
    )
    
    # Combine with previous mask
    composite_mask_3 = np.maximum(composite_mask_3, composite_mask_2)
    
    print(f"Result: {len(placements_3)} stars placed")
    
    # Save final result
    result_img_3 = Image.fromarray((composite_mask_3 * 255).astype(np.uint8))
    result_img_3.save("test_chain_step3_final.png")
    print("Saved: test_chain_step3_final.png")
    
    return len(placements_1), len(placements_2), len(placements_3)


def test_with_exclusion():
    """Test chaining with exclusion mask"""
    print("\n" + "="*60)
    print("TEST: Chain with Exclusion (Use step 1 as exclusion for step 2)")
    print("="*60)
    
    width, height = 512, 512
    region_mask = np.ones((height, width), dtype=np.float32)
    
    # Step 1: Place large circles
    print("\nStep 1: Placing large circles...")
    circle_mask = create_circle(100)
    
    composite_mask_1, placements_1 = place_shapes_in_region(
        shape_mask=circle_mask,
        region_mask=region_mask,
        count=10,
        scale_min=0.15,
        scale_max=0.25,
        rotation_min=0.0,
        rotation_max=0.0,
        overlap_ratio=0.1,
        coverage_min=0.0,
        random_seed=42,
    )
    
    print(f"Result: {len(placements_1)} large circles placed")
    
    # Step 2: Place small hearts, avoiding large circles
    print("\nStep 2: Placing small hearts (avoiding circles)...")
    heart_mask = create_heart(100)
    
    composite_mask_2, placements_2 = place_shapes_in_region(
        shape_mask=heart_mask,
        region_mask=region_mask,
        count=30,
        scale_min=0.05,
        scale_max=0.10,
        rotation_min=-30.0,
        rotation_max=30.0,
        overlap_ratio=0.3,
        coverage_min=0.0,
        exclusion_mask=composite_mask_1,  # Use circles as exclusion zones
        exclusion_tolerance=0.1,
        random_seed=123,
    )
    
    # Combine
    composite_mask_final = np.maximum(composite_mask_2, composite_mask_1)
    
    print(f"Result: {len(placements_2)} small hearts placed around circles")
    
    # Save result
    result_img = Image.fromarray((composite_mask_final * 255).astype(np.uint8))
    result_img.save("test_chain_exclusion.png")
    print("Saved: test_chain_exclusion.png")
    
    return len(placements_1), len(placements_2)


if __name__ == "__main__":
    print("\n" + "="*60)
    print("Testing Chain Placement Feature")
    print("="*60)
    
    # Test 1: Simple chaining
    count_c, count_h, count_s = test_chain_placement()
    
    # Test 2: Chaining with exclusion
    count_c2, count_h2 = test_with_exclusion()
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    print(f"Simple Chain: {count_c} circles + {count_h} hearts + {count_s} stars")
    print(f"With Exclusion: {count_c2} circles + {count_h2} hearts")
    print("\nAll tests completed successfully!")
    print("="*60)
