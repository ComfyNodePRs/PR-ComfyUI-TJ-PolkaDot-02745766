"""Test ColoredMaskCompositor node"""
import numpy as np
from PIL import Image
from utils.shapes import create_circle, create_heart, create_star


def create_test_base_image():
    """Create a simple gradient base image"""
    width, height = 512, 512
    
    # Create gradient from white to gray
    image = np.zeros((height, width, 3), dtype=np.float32)
    for y in range(height):
        value = 1.0 - (y / height) * 0.5  # 1.0 (top) to 0.5 (bottom)
        image[y, :, :] = value
    
    return image


def create_test_masks():
    """Create test masks at different positions"""
    width, height = 512, 512
    
    # Create shapes
    circle = create_circle(100)
    heart = create_heart(100)
    star = create_star(100)
    
    # Create mask canvases
    mask1 = np.zeros((height, width), dtype=np.float32)
    mask2 = np.zeros((height, width), dtype=np.float32)
    mask3 = np.zeros((height, width), dtype=np.float32)
    
    # Place circle (top-left)
    y1, x1 = 100, 100
    mask1[y1:y1+100, x1:x1+100] = circle
    
    # Place heart (top-right)
    y2, x2 = 100, 312
    mask2[y2:y2+100, x2:x2+100] = heart
    
    # Place star (bottom-center)
    y3, x3 = 312, 206
    mask3[y3:y3+100, x3:x3+100] = star
    
    return mask1, mask2, mask3


def test_normal_blend():
    """Test normal blend mode"""
    print("\n" + "="*60)
    print("TEST 1: Normal Blend Mode")
    print("="*60)
    
    base_image = create_test_base_image()
    mask1, mask2, mask3 = create_test_masks()
    
    # Simulate node execution
    result = base_image.copy()
    
    # Red circle
    color1 = np.array([1.0, 0.0, 0.0])
    alpha1 = np.expand_dims(mask1, axis=-1)
    colored1 = np.zeros_like(result)
    colored1[:, :] = color1
    result = result * (1.0 - alpha1) + colored1 * alpha1
    
    # Green heart
    color2 = np.array([0.0, 1.0, 0.0])
    alpha2 = np.expand_dims(mask2, axis=-1)
    colored2 = np.zeros_like(result)
    colored2[:, :] = color2
    result = result * (1.0 - alpha2) + colored2 * alpha2
    
    # Blue star
    color3 = np.array([0.0, 0.0, 1.0])
    alpha3 = np.expand_dims(mask3, axis=-1)
    colored3 = np.zeros_like(result)
    colored3[:, :] = color3
    result = result * (1.0 - alpha3) + colored3 * alpha3
    
    # Save result
    result_uint8 = (np.clip(result, 0, 1) * 255).astype(np.uint8)
    img = Image.fromarray(result_uint8)
    img.save("test_compositor_normal.png")
    print("Saved: test_compositor_normal.png")


def test_multiply_blend():
    """Test multiply blend mode"""
    print("\n" + "="*60)
    print("TEST 2: Multiply Blend Mode")
    print("="*60)
    
    base_image = create_test_base_image()
    mask1, mask2, mask3 = create_test_masks()
    
    result = base_image.copy()
    
    # Red circle (multiply)
    color1 = np.array([1.0, 0.0, 0.0])
    alpha1 = np.expand_dims(mask1, axis=-1)
    colored1 = np.zeros_like(result)
    colored1[:, :] = color1
    blended1 = result * colored1
    result = result * (1.0 - alpha1) + blended1 * alpha1
    
    # Yellow heart (multiply)
    color2 = np.array([1.0, 1.0, 0.0])
    alpha2 = np.expand_dims(mask2, axis=-1)
    colored2 = np.zeros_like(result)
    colored2[:, :] = color2
    blended2 = result * colored2
    result = result * (1.0 - alpha2) + blended2 * alpha2
    
    # Cyan star (multiply)
    color3 = np.array([0.0, 1.0, 1.0])
    alpha3 = np.expand_dims(mask3, axis=-1)
    colored3 = np.zeros_like(result)
    colored3[:, :] = color3
    blended3 = result * colored3
    result = result * (1.0 - alpha3) + blended3 * alpha3
    
    # Save result
    result_uint8 = (np.clip(result, 0, 1) * 255).astype(np.uint8)
    img = Image.fromarray(result_uint8)
    img.save("test_compositor_multiply.png")
    print("Saved: test_compositor_multiply.png")


def test_opacity():
    """Test opacity variations"""
    print("\n" + "="*60)
    print("TEST 3: Opacity Variations (50%, 75%, 100%)")
    print("="*60)
    
    base_image = create_test_base_image()
    mask1, mask2, mask3 = create_test_masks()
    
    result = base_image.copy()
    
    # Red circle (50% opacity)
    color1 = np.array([1.0, 0.0, 0.0])
    alpha1 = np.expand_dims(mask1 * 0.5, axis=-1)
    colored1 = np.zeros_like(result)
    colored1[:, :] = color1
    result = result * (1.0 - alpha1) + colored1 * alpha1
    
    # Green heart (75% opacity)
    color2 = np.array([0.0, 1.0, 0.0])
    alpha2 = np.expand_dims(mask2 * 0.75, axis=-1)
    colored2 = np.zeros_like(result)
    colored2[:, :] = color2
    result = result * (1.0 - alpha2) + colored2 * alpha2
    
    # Blue star (100% opacity)
    color3 = np.array([0.0, 0.0, 1.0])
    alpha3 = np.expand_dims(mask3 * 1.0, axis=-1)
    colored3 = np.zeros_like(result)
    colored3[:, :] = color3
    result = result * (1.0 - alpha3) + colored3 * alpha3
    
    # Save result
    result_uint8 = (np.clip(result, 0, 1) * 255).astype(np.uint8)
    img = Image.fromarray(result_uint8)
    img.save("test_compositor_opacity.png")
    print("Saved: test_compositor_opacity.png")


def test_overlay_blend():
    """Test overlay blend mode"""
    print("\n" + "="*60)
    print("TEST 4: Overlay Blend Mode")
    print("="*60)
    
    base_image = create_test_base_image()
    mask1, mask2, mask3 = create_test_masks()
    
    result = base_image.copy()
    
    # Red circle (overlay)
    color1 = np.array([1.0, 0.0, 0.0])
    alpha1 = np.expand_dims(mask1, axis=-1)
    colored1 = np.zeros_like(result)
    colored1[:, :] = color1
    mask_overlay = result < 0.5
    blended1 = np.where(
        mask_overlay,
        2.0 * result * colored1,
        1.0 - 2.0 * (1.0 - result) * (1.0 - colored1)
    )
    result = result * (1.0 - alpha1) + blended1 * alpha1
    
    # Magenta heart (overlay)
    color2 = np.array([1.0, 0.0, 1.0])
    alpha2 = np.expand_dims(mask2, axis=-1)
    colored2 = np.zeros_like(result)
    colored2[:, :] = color2
    mask_overlay2 = result < 0.5
    blended2 = np.where(
        mask_overlay2,
        2.0 * result * colored2,
        1.0 - 2.0 * (1.0 - result) * (1.0 - colored2)
    )
    result = result * (1.0 - alpha2) + blended2 * alpha2
    
    # Yellow star (overlay)
    color3 = np.array([1.0, 1.0, 0.0])
    alpha3 = np.expand_dims(mask3, axis=-1)
    colored3 = np.zeros_like(result)
    colored3[:, :] = color3
    mask_overlay3 = result < 0.5
    blended3 = np.where(
        mask_overlay3,
        2.0 * result * colored3,
        1.0 - 2.0 * (1.0 - result) * (1.0 - colored3)
    )
    result = result * (1.0 - alpha3) + blended3 * alpha3
    
    # Save result
    result_uint8 = (np.clip(result, 0, 1) * 255).astype(np.uint8)
    img = Image.fromarray(result_uint8)
    img.save("test_compositor_overlay.png")
    print("Saved: test_compositor_overlay.png")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("Testing ColoredMaskCompositor Node")
    print("="*60)
    
    test_normal_blend()
    test_multiply_blend()
    test_opacity()
    test_overlay_blend()
    
    print("\n" + "="*60)
    print("All tests completed!")
    print("="*60)
