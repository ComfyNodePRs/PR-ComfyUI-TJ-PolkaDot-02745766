"""Shape generation utilities for creating mask patterns"""

import numpy as np
from PIL import Image, ImageDraw
from typing import Tuple


def create_circle(
    size: int,
    diameter_ratio: float = 1.0,
    feather: int = 0
) -> np.ndarray:
    """
    Create a circular mask

    Args:
        size: Size of the square canvas (width and height)
        diameter_ratio: Ratio of circle diameter to canvas size (0.0-1.0)
        feather: Blur/feather amount at edges (in pixels)

    Returns:
        numpy array of shape (size, size) with values 0-255
    """
    img = Image.new('L', (size, size), 0)
    draw = ImageDraw.Draw(img)

    # Calculate circle bounds
    radius = (size * diameter_ratio) / 2
    center = size / 2
    left = center - radius
    top = center - radius
    right = center + radius
    bottom = center + radius

    draw.ellipse([left, top, right, bottom], fill=255)

    if feather > 0:
        from PIL import ImageFilter
        img = img.filter(ImageFilter.GaussianBlur(radius=feather))

    return np.array(img, dtype=np.float32) / 255.0


def create_heart(
    size: int,
    scale: float = 0.8,
    feather: int = 0
) -> np.ndarray:
    """
    Create a heart-shaped mask inscribed in a circle

    Args:
        size: Size of the square canvas
        scale: Scale of the heart (0.0-1.0)
        feather: Blur amount at edges

    Returns:
        numpy array of shape (size, size) with values 0-1
    """
    img = Image.new('L', (size, size), 0)
    draw = ImageDraw.Draw(img)

    # Heart shape using parametric equations
    center_x = size / 2
    center_y = size / 2
    radius = (size * scale) / 2

    # Parametric heart curve: x = 16*sin^3(t), y = -(13*cos(t) - 5*cos(2t) - 2*cos(3t) - cos(4t))
    # The curve's maximum extent is approximately 21 units in the y-direction (from top to bottom)
    # We need to normalize by the actual maximum extent to inscribe in circle

    # Calculate actual max extent of the parametric heart
    max_extent = 0
    for t in np.linspace(0, 2 * np.pi, 100):
        x = 16 * np.sin(t) ** 3
        y = -(13 * np.cos(t) - 5 * np.cos(2*t) - 2 * np.cos(3*t) - np.cos(4*t))
        extent = np.sqrt(x**2 + y**2)
        max_extent = max(max_extent, extent)

    # Scale to inscribe in circle
    heart_scale = radius / max_extent

    points = []
    for t in np.linspace(0, 2 * np.pi, 100):
        # Parametric heart curve
        x = 16 * np.sin(t) ** 3
        y = -(13 * np.cos(t) - 5 * np.cos(2*t) - 2 * np.cos(3*t) - np.cos(4*t))

        points.append((center_x + x * heart_scale, center_y + y * heart_scale))

    draw.polygon(points, fill=255)

    if feather > 0:
        from PIL import ImageFilter
        img = img.filter(ImageFilter.GaussianBlur(radius=feather))

    return np.array(img, dtype=np.float32) / 255.0


def create_star(
    size: int,
    points: int = 5,
    scale: float = 0.8,
    inner_radius_ratio: float = 0.4,
    feather: int = 0
) -> np.ndarray:
    """
    Create a star-shaped mask

    Args:
        size: Size of the square canvas
        points: Number of star points
        scale: Scale of the star (0.0-1.0)
        inner_radius_ratio: Ratio of inner radius to outer radius
        feather: Blur amount at edges

    Returns:
        numpy array of shape (size, size) with values 0-1
    """
    img = Image.new('L', (size, size), 0)
    draw = ImageDraw.Draw(img)

    center_x = size / 2
    center_y = size / 2
    outer_radius = (size * scale) / 2
    inner_radius = outer_radius * inner_radius_ratio

    star_points = []
    for i in range(points * 2):
        angle = (i * np.pi / points) - (np.pi / 2)
        radius = outer_radius if i % 2 == 0 else inner_radius
        x = center_x + radius * np.cos(angle)
        y = center_y + radius * np.sin(angle)
        star_points.append((x, y))

    draw.polygon(star_points, fill=255)

    if feather > 0:
        from PIL import ImageFilter
        img = img.filter(ImageFilter.GaussianBlur(radius=feather))

    return np.array(img, dtype=np.float32) / 255.0


def create_diamond(
    size: int,
    scale: float = 0.8,
    feather: int = 0
) -> np.ndarray:
    """
    Create a diamond-shaped mask

    Args:
        size: Size of the square canvas
        scale: Scale of the diamond (0.0-1.0)
        feather: Blur amount at edges

    Returns:
        numpy array of shape (size, size) with values 0-1
    """
    img = Image.new('L', (size, size), 0)
    draw = ImageDraw.Draw(img)

    center = size / 2
    half_size = (size * scale) / 2

    # Diamond is a rotated square
    points = [
        (center, center - half_size),  # top
        (center + half_size, center),  # right
        (center, center + half_size),  # bottom
        (center - half_size, center),  # left
    ]

    draw.polygon(points, fill=255)

    if feather > 0:
        from PIL import ImageFilter
        img = img.filter(ImageFilter.GaussianBlur(radius=feather))

    return np.array(img, dtype=np.float32) / 255.0


def create_square(
    size: int,
    scale: float = 0.8,
    feather: int = 0
) -> np.ndarray:
    """
    Create a square-shaped mask inscribed in a circle

    Args:
        size: Size of the square canvas
        scale: Scale of the square (0.0-1.0)
        feather: Blur amount at edges

    Returns:
        numpy array of shape (size, size) with values 0-1
    """
    img = Image.new('L', (size, size), 0)
    draw = ImageDraw.Draw(img)

    center = size / 2
    # For a square inscribed in a circle: side = diameter / sqrt(2)
    # So half_side = radius / sqrt(2)
    radius = (size * scale) / 2
    half_side = radius / np.sqrt(2)

    points = [
        (center - half_side, center - half_side),  # top-left
        (center + half_side, center - half_side),  # top-right
        (center + half_side, center + half_side),  # bottom-right
        (center - half_side, center + half_side),  # bottom-left
    ]

    draw.polygon(points, fill=255)

    if feather > 0:
        from PIL import ImageFilter
        img = img.filter(ImageFilter.GaussianBlur(radius=feather))

    return np.array(img, dtype=np.float32) / 255.0


def create_hexagon(
    size: int,
    scale: float = 0.8,
    feather: int = 0
) -> np.ndarray:
    """
    Create a hexagon-shaped mask

    Args:
        size: Size of the square canvas
        scale: Scale of the hexagon (0.0-1.0)
        feather: Blur amount at edges

    Returns:
        numpy array of shape (size, size) with values 0-1
    """
    img = Image.new('L', (size, size), 0)
    draw = ImageDraw.Draw(img)

    center_x = size / 2
    center_y = size / 2
    radius = (size * scale) / 2

    points = []
    for i in range(6):
        angle = (i * 60 - 90) * np.pi / 180  # Start from top
        x = center_x + radius * np.cos(angle)
        y = center_y + radius * np.sin(angle)
        points.append((x, y))

    draw.polygon(points, fill=255)

    if feather > 0:
        from PIL import ImageFilter
        img = img.filter(ImageFilter.GaussianBlur(radius=feather))

    return np.array(img, dtype=np.float32) / 255.0


def create_triangle(
    size: int,
    scale: float = 0.8,
    feather: int = 0
) -> np.ndarray:
    """
    Create an equilateral triangle inscribed in a circle

    Args:
        size: Size of the square canvas
        scale: Scale of the triangle (0.0-1.0)
        feather: Blur amount at edges

    Returns:
        numpy array of shape (size, size) with values 0-1
    """
    img = Image.new('L', (size, size), 0)
    draw = ImageDraw.Draw(img)

    center_x = size / 2
    center_y = size / 2
    radius = (size * scale) / 2

    # Equilateral triangle inscribed in circle - vertices are on the circle
    points = []
    for i in range(3):
        angle = (i * 120 - 90) * np.pi / 180  # Start from top
        x = center_x + radius * np.cos(angle)
        y = center_y + radius * np.sin(angle)
        points.append((x, y))

    draw.polygon(points, fill=255)

    if feather > 0:
        from PIL import ImageFilter
        img = img.filter(ImageFilter.GaussianBlur(radius=feather))

    return np.array(img, dtype=np.float32) / 255.0


def create_cross(
    size: int,
    scale: float = 0.8,
    arm_width_ratio: float = 0.3,
    feather: int = 0
) -> np.ndarray:
    """
    Create a cross/plus-shaped mask inscribed in a circle

    Args:
        size: Size of the square canvas
        scale: Scale of the cross (0.0-1.0)
        arm_width_ratio: Width of cross arms relative to length (0.0-1.0)
        feather: Blur amount at edges

    Returns:
        numpy array of shape (size, size) with values 0-1
    """
    img = Image.new('L', (size, size), 0)
    draw = ImageDraw.Draw(img)

    center = size / 2
    # Cross arms extend to the circle radius
    radius = (size * scale) / 2
    half_width = radius * arm_width_ratio

    # Draw vertical bar
    draw.rectangle([
        center - half_width,
        center - radius,
        center + half_width,
        center + radius
    ], fill=255)

    # Draw horizontal bar
    draw.rectangle([
        center - radius,
        center - half_width,
        center + radius,
        center + half_width
    ], fill=255)

    if feather > 0:
        from PIL import ImageFilter
        img = img.filter(ImageFilter.GaussianBlur(radius=feather))

    return np.array(img, dtype=np.float32) / 255.0


def create_moon(
    size: int,
    scale: float = 0.8,
    crescent: float = 0.3,
    feather: int = 0
) -> np.ndarray:
    """
    Create a crescent moon-shaped mask

    Args:
        size: Size of the square canvas
        scale: Scale of the moon (0.0-1.0)
        crescent: How much of crescent (0.0=full circle, 0.5=half moon, 0.9=thin crescent)
        feather: Blur amount at edges

    Returns:
        numpy array of shape (size, size) with values 0-1
    """
    img = Image.new('L', (size, size), 0)
    draw = ImageDraw.Draw(img)

    center = size / 2
    radius = (size * scale) / 2

    # Draw main circle
    left = center - radius
    top = center - radius
    right = center + radius
    bottom = center + radius
    draw.ellipse([left, top, right, bottom], fill=255)

    # Draw overlapping circle to create crescent
    offset = radius * crescent * 1.5
    left2 = center - radius + offset
    top2 = center - radius
    right2 = center + radius + offset
    bottom2 = center + radius
    draw.ellipse([left2, top2, right2, bottom2], fill=0)

    if feather > 0:
        from PIL import ImageFilter
        img = img.filter(ImageFilter.GaussianBlur(radius=feather))

    return np.array(img, dtype=np.float32) / 255.0


def create_flower(
    size: int,
    petals: int = 5,
    scale: float = 0.8,
    feather: int = 0
) -> np.ndarray:
    """
    Create a flower-shaped mask inscribed in a circle

    Args:
        size: Size of the square canvas
        petals: Number of petals (3-12)
        scale: Scale of the flower (0.0-1.0)
        feather: Blur amount at edges

    Returns:
        numpy array of shape (size, size) with values 0-1
    """
    img = Image.new('L', (size, size), 0)
    draw = ImageDraw.Draw(img)

    center_x = size / 2
    center_y = size / 2
    radius = (size * scale) / 2

    # Petal centers are at 60% of radius, petals themselves are 40% of radius
    # This ensures the flower fits within the circle
    petal_center_distance = radius * 0.6
    petal_radius = radius * 0.4

    # Draw petals
    for i in range(petals):
        angle = (i * 360 / petals) * np.pi / 180
        petal_x = center_x + petal_center_distance * np.cos(angle)
        petal_y = center_y + petal_center_distance * np.sin(angle)

        left = petal_x - petal_radius
        top = petal_y - petal_radius
        right = petal_x + petal_radius
        bottom = petal_y + petal_radius

        draw.ellipse([left, top, right, bottom], fill=255)

    # Draw center circle (20% of radius)
    center_radius = radius * 0.2
    draw.ellipse([
        center_x - center_radius,
        center_y - center_radius,
        center_x + center_radius,
        center_y + center_radius
    ], fill=255)

    if feather > 0:
        from PIL import ImageFilter
        img = img.filter(ImageFilter.GaussianBlur(radius=feather))

    return np.array(img, dtype=np.float32) / 255.0


def create_shape(
    shape_type: str,
    size: int,
    scale: float = 0.8,
    feather: int = 0,
    **kwargs
) -> np.ndarray:
    """
    Create a shape mask based on type

    Args:
        shape_type: Type of shape (circle, heart, star, diamond, square, hexagon, triangle, cross, moon, flower)
        size: Size of the square canvas
        scale: Scale of the shape (0.0-1.0)
        feather: Blur amount at edges
        **kwargs: Additional shape-specific parameters

    Returns:
        numpy array of shape (size, size) with values 0-1
    """
    shape_type = shape_type.lower()

    if shape_type == "circle":
        return create_circle(size, diameter_ratio=scale, feather=feather)
    elif shape_type == "heart":
        return create_heart(size, scale=scale, feather=feather)
    elif shape_type == "star":
        return create_star(
            size,
            scale=scale,
            feather=feather,
            points=kwargs.get("star_points", 5),
            inner_radius_ratio=kwargs.get("inner_radius_ratio", 0.4)
        )
    elif shape_type == "diamond":
        return create_diamond(size, scale=scale, feather=feather)
    elif shape_type == "square":
        return create_square(size, scale=scale, feather=feather)
    elif shape_type == "hexagon":
        return create_hexagon(size, scale=scale, feather=feather)
    elif shape_type == "triangle":
        return create_triangle(size, scale=scale, feather=feather)
    elif shape_type == "cross":
        return create_cross(size, scale=scale, feather=feather, arm_width_ratio=kwargs.get("arm_width_ratio", 0.3))
    elif shape_type == "moon":
        return create_moon(size, scale=scale, feather=feather, crescent=kwargs.get("crescent", 0.3))
    elif shape_type == "flower":
        return create_flower(size, scale=scale, feather=feather, petals=kwargs.get("petals", 5))
    else:
        raise ValueError(f"Unknown shape type: {shape_type}")
