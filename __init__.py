from .kling_node import RunPodKlingI2V

NODE_CLASS_MAPPINGS = {
    "RunPodKlingI2V": RunPodKlingI2V
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "RunPodKlingI2V": "Kling 2.1 I2V (RunPod)"
}

__all__ = ['NODE_CLASS_MAPPINGS', 'NODE_DISPLAY_NAME_MAPPINGS']