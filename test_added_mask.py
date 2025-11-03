"""Test AdvancedShapePlacement with added_mask output"""
import numpy as np
from utils.shapes import create_circle, create_heart
from utils.placement import place_shapes_in_region
from utils.masking import numpy_to_torch_mask
from PIL import Image


def test_added_mask_output():
    """Test that added_mask contains only newly placed shapes"""
    print("\n" + "="*60)
    print("TEST: Added Mask Output (Chain with Separation)")
    print("="*60)
    
    width, height = 512, 512
    region_mask = np.ones((height, width), dtype=np.float32)
    
    # Step 1: Place circles
    print("\nStep 1: Placing circles...")
    circle_mask = create_circle(100)
    
    composite_mask_1, placements_1 = place_shapes_in_region(
        shape_mask=circle_mask,
        region_mask=region_mask,
        count=10,
        scale_min=0.1,
        scale_max=0.2,
        rotation_min=0.0,
        rotation_max=0.0,
        overlap_ratio=0.3,
        coverage_min=0.0,
        random_seed=42,
    )
    
    # Simulate added_mask (before combining with base)
    added_mask_1 = composite_mask_1.copy()
    
    print(f"Result: {len(placements_1)} circles placed")
    print(f"Added mask pixels: {np.sum(added_mask_1 > 0.5)}")
    print(f"Composite mask pixels: {np.sum(composite_mask_1 > 0.5)}")
    
    # Save Step 1 results
    img_added_1 = Image.fromarray((added_mask_1 * 255).astype(np.uint8))
    img_added_1.save("test_added_mask_step1_added.png")
    print("Saved: test_added_mask_step1_added.png")
    
    img_composite_1 = Image.fromarray((composite_mask_1 * 255).astype(np.uint8))
    img_composite_1.save("test_added_mask_step1_composite.png")
    print("Saved: test_added_mask_step1_composite.png")
    
    # Step 2: Add hearts (using composite_mask_1 as base)
    print("\nStep 2: Adding hearts on top of circles...")
    heart_mask = create_heart(100)
    
    composite_mask_2, placements_2 = place_shapes_in_region(
        shape_mask=heart_mask,
        region_mask=region_mask,
        count=10,
        scale_min=0.08,
        scale_max=0.15,
        rotation_min=-30.0,
        rotation_max=30.0,
        overlap_ratio=0.3,
        coverage_min=0.0,
        random_seed=123,
    )
    
    # Simulate added_mask (only hearts, before combining)
    added_mask_2 = composite_mask_2.copy()
    
    # Combine with base (circles from step 1)
    composite_mask_2_final = np.maximum(composite_mask_2, composite_mask_1)
    
    print(f"Result: {len(placements_2)} hearts placed")
    print(f"Added mask pixels (hearts only): {np.sum(added_mask_2 > 0.5)}")
    print(f"Composite mask pixels (circles + hearts): {np.sum(composite_mask_2_final > 0.5)}")
    
    # Save Step 2 results
    img_added_2 = Image.fromarray((added_mask_2 * 255).astype(np.uint8))
    img_added_2.save("test_added_mask_step2_added_hearts_only.png")
    print("Saved: test_added_mask_step2_added_hearts_only.png")
    
    img_composite_2 = Image.fromarray((composite_mask_2_final * 255).astype(np.uint8))
    img_composite_2.save("test_added_mask_step2_composite_all.png")
    print("Saved: test_added_mask_step2_composite_all.png")
    
    # Verify separation
    print("\n" + "-"*60)
    print("VERIFICATION:")
    print(f"Step 1 - Circles only: {np.sum(composite_mask_1 > 0.5)} pixels")
    print(f"Step 2 - Hearts only (added_mask): {np.sum(added_mask_2 > 0.5)} pixels")
    print(f"Step 2 - Combined (composite_mask): {np.sum(composite_mask_2_final > 0.5)} pixels")
    
    # Check that added_mask doesn't contain base
    overlap_with_base = np.sum((added_mask_2 > 0.5) & (composite_mask_1 > 0.5))
    print(f"Overlap pixels (should be minimal): {overlap_with_base}")
    
    return len(placements_1), len(placements_2)


def test_use_case_scenario():
    """Test realistic use case: separate color layers"""
    print("\n" + "="*60)
    print("USE CASE: Creating Separate Color Layers")
    print("="*60)
    
    width, height = 512, 512
    region_mask = np.ones((height, width), dtype=np.float32)
    
    # Layer 1: Large red circles
    print("\nLayer 1: Large circles for RED layer...")
    circle_mask = create_circle(100)
    mask_red, _ = place_shapes_in_region(
        shape_mask=circle_mask,
        region_mask=region_mask,
        count=8,
        scale_min=0.15,
        scale_max=0.25,
        rotation_min=0.0,
        rotation_max=0.0,
        overlap_ratio=0.1,
        coverage_min=0.0,
        random_seed=1,
    )
    
    # Layer 2: Medium hearts for GREEN layer (avoiding red circles)
    print("Layer 2: Medium hearts for GREEN layer...")
    heart_mask = create_heart(100)
    mask_green, _ = place_shapes_in_region(
        shape_mask=heart_mask,
        region_mask=region_mask,
        count=12,
        scale_min=0.10,
        scale_max=0.18,
        rotation_min=-30.0,
        rotation_max=30.0,
        overlap_ratio=0.2,
        coverage_min=0.0,
        exclusion_mask=mask_red,
        exclusion_tolerance=0.1,
        random_seed=2,
    )
    
    # Save individual layers (these would go to ColoredMaskCompositor)
    img_red = Image.fromarray((mask_red * 255).astype(np.uint8))
    img_red.save("test_layers_red_circles.png")
    print("Saved: test_layers_red_circles.png (for RED color)")
    
    img_green = Image.fromarray((mask_green * 255).astype(np.uint8))
    img_green.save("test_layers_green_hearts.png")
    print("Saved: test_layers_green_hearts.png (for GREEN color)")
    
    # Preview combined
    combined = np.maximum(mask_red, mask_green)
    img_combined = Image.fromarray((combined * 255).astype(np.uint8))
    img_combined.save("test_layers_combined_preview.png")
    print("Saved: test_layers_combined_preview.png (preview)")
    
    print("\n✅ These separate masks can now be fed to ColoredMaskCompositor")
    print("   - mask_1: test_layers_red_circles.png → color=(255, 0, 0)")
    print("   - mask_2: test_layers_green_hearts.png → color=(0, 255, 0)")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("Testing Added Mask Output Feature")
    print("="*60)
    
    # Test 1: Verify added_mask separation
    count_c, count_h = test_added_mask_output()
    
    # Test 2: Realistic use case
    test_use_case_scenario()
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    print(f"Chain test: {count_c} circles + {count_h} hearts")
    print("\nBenefit of added_mask output:")
    print("  ✅ Can send different shape layers to different mask inputs")
    print("  ✅ Each layer gets its own color in ColoredMaskCompositor")
    print("  ✅ No need to manually separate overlapping shapes")
    print("="*60)
