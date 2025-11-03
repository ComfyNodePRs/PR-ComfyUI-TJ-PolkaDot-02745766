"""Test placement efficiency and coverage"""
import numpy as np
from utils.shapes import create_heart, create_circle
from utils.placement import place_shapes_in_region
from PIL import Image


def test_placement_efficiency():
    """Test how many attempts are needed vs actual placements"""
    print("\n" + "="*60)
    print("TEST: Placement Efficiency")
    print("="*60)
    
    width, height = 614, 1000
    region_mask = np.ones((height, width), dtype=np.float32)
    heart_mask = create_heart(200)
    
    print(f"\nCanvas: {height}x{width}")
    print(f"Shape: heart 200px")
    
    # Test with different overlap ratios
    test_cases = [
        (100, 0.3, "strict overlap (0.3)"),
        (100, 0.5, "medium overlap (0.5)"),
        (100, 0.7, "loose overlap (0.7)"),
    ]
    
    for count, overlap, description in test_cases:
        print(f"\n{description}:")
        print(f"  Target: {count} shapes, overlap_ratio: {overlap}")
        
        composite_mask, placements = place_shapes_in_region(
            shape_mask=heart_mask,
            region_mask=region_mask,
            count=count,
            scale_min=0.05,
            scale_max=0.15,
            rotation_min=-30.0,
            rotation_max=30.0,
            overlap_ratio=overlap,
            coverage_min=0.0,
            random_seed=42,
            max_consecutive_fails=100,
        )
        
        print(f"  Result: {len(placements)}/{count} shapes placed")
        
        # Calculate efficiency
        if len(placements) > 0:
            # Estimate attempts from metadata (not directly available, but we can see from output)
            print(f"  Success: {len(placements) == count}")
        
        # Save result
        filename = f"test_efficiency_overlap_{int(overlap*10)}.png"
        result_img = Image.fromarray((composite_mask * 255).astype(np.uint8))
        result_img.save(filename)
        print(f"  Saved: {filename}")


def test_dense_placement():
    """Test very dense placement similar to the user's image"""
    print("\n" + "="*60)
    print("TEST: Dense Placement (like user's image)")
    print("="*60)
    
    width, height = 614, 1000
    region_mask = np.ones((height, width), dtype=np.float32)
    heart_mask = create_heart(200)
    
    print(f"\nCanvas: {height}x{width}")
    print(f"Target: 150 hearts with high overlap tolerance")
    
    composite_mask, placements = place_shapes_in_region(
        shape_mask=heart_mask,
        region_mask=region_mask,
        count=150,
        scale_min=0.04,
        scale_max=0.20,
        rotation_min=-30.0,
        rotation_max=30.0,
        overlap_ratio=0.8,  # Allow high overlap
        coverage_min=0.0,
        random_seed=42,
        max_consecutive_fails=200,  # Increase tolerance
        max_attempts=10000,  # Increase max attempts
    )
    
    print(f"\nResult: {len(placements)}/150 shapes placed")
    
    # Analyze coverage
    coverage_percent = (np.sum(composite_mask > 0.5) / (height * width)) * 100
    print(f"Canvas coverage: {coverage_percent:.1f}%")
    
    # Check distribution
    positions_x = [p['x'] for p in placements]
    positions_y = [p['y'] for p in placements]
    
    # Divide canvas into 3x3 grid and count placements in each cell
    grid_size = 3
    cell_width = width // grid_size
    cell_height = height // grid_size
    
    print(f"\nDistribution across {grid_size}x{grid_size} grid:")
    for row in range(grid_size):
        row_str = "  "
        for col in range(grid_size):
            x_min = col * cell_width
            x_max = (col + 1) * cell_width
            y_min = row * cell_height
            y_max = (row + 1) * cell_height
            
            count_in_cell = sum(1 for x, y in zip(positions_x, positions_y) 
                               if x_min <= x < x_max and y_min <= y < y_max)
            row_str += f"{count_in_cell:3d} "
        print(row_str)
    
    # Check bottom center specifically
    bottom_center_count = sum(1 for x, y in zip(positions_x, positions_y)
                             if width//3 <= x < 2*width//3 and 2*height//3 <= y < height)
    print(f"\nBottom center region: {bottom_center_count} shapes")
    
    # Save result
    result_img = Image.fromarray((composite_mask * 255).astype(np.uint8))
    result_img.save("test_dense_placement.png")
    print(f"Saved: test_dense_placement.png")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("Placement Efficiency Testing")
    print("="*60)
    
    test_placement_efficiency()
    test_dense_placement()
    
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    print("Check output images and distribution statistics")
    print("="*60)
