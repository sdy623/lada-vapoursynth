import numpy as np

def create_mask(image: np.ndarray, threshold: int = 128) -> np.ndarray:
    """
    Creates a binary mask from the input image based on a threshold.
    
    Parameters:
        image (np.ndarray): Input image array.
        threshold (int): Threshold value for mask creation.
        
    Returns:
        np.ndarray: Binary mask where pixels above the threshold are set to 1, others to 0.
    """
    return (image > threshold).astype(np.uint8)

def apply_mask(image: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """
    Applies a binary mask to the input image.
    
    Parameters:
        image (np.ndarray): Input image array.
        mask (np.ndarray): Binary mask array.
        
    Returns:
        np.ndarray: Image with the mask applied.
    """
    return image * mask[..., np.newaxis]

def generate_blend_mask(mask: np.ndarray) -> np.ndarray:
    """
    Generates a blend mask from a binary mask for smooth blending.
    
    Parameters:
        mask (np.ndarray): Binary mask array.
        
    Returns:
        np.ndarray: Blend mask with smooth edges.
    """
    from scipy.ndimage import gaussian_filter
    blend_mask = gaussian_filter(mask.astype(float), sigma=1)
    return np.clip(blend_mask, 0, 1)  # Ensure values are between 0 and 1

def resize_mask(mask: np.ndarray, new_size: tuple) -> np.ndarray:
    """
    Resizes the mask to the new size.
    
    Parameters:
        mask (np.ndarray): Input mask array.
        new_size (tuple): New size as (width, height).
        
    Returns:
        np.ndarray: Resized mask.
    """
    from skimage.transform import resize
    return resize(mask, new_size, order=0, anti_aliasing=False, mode='reflect')  # Use nearest neighbor for binary mask