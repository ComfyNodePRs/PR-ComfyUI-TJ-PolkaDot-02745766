"""
PolkaDot Collage - ComfyUI Custom Nodes
水玉コラージュを簡単に作成できるノード群
"""

from .nodes import PolkaDotExtension

__version__ = "0.1.0"

async def comfy_entrypoint() -> PolkaDotExtension:
    """ComfyUI v3 entrypoint"""
    return PolkaDotExtension()
