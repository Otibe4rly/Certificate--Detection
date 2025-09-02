"""
Image Processor Utility
Handles image loading, preprocessing, and enhancement for certificate detection
"""

import os
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Optional, Tuple, List
import fitz  # PyMuPDF for PDF processing
import io # Added missing import for io

logger = logging.getLogger(__name__)

class ImageProcessor:
    """
    Image processing utility for certificate detection
    """
    
    def __init__(self):
        """Initialize the image processor"""
        self.supported_formats = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.pdf'}
        self.max_image_size = (1920, 1920)  # Maximum image dimensions
        self.target_size = (640, 640)  # Target size for YOLO model
        
    def load_image(self, file_path: str) -> Optional[np.ndarray]:
        """
        Load image from file path
        
        Args:
            file_path: Path to the image file
            
        Returns:
            np.ndarray: Loaded image as numpy array, or None if failed
        """
        try:
            if not os.path.exists(file_path):
                logger.error(f"File not found: {file_path}")
                return None
            
            file_ext = os.path.splitext(file_path)[1].lower()
            
            if file_ext == '.pdf':
                return self._load_pdf(file_path)
            elif file_ext in {'.jpg', '.jpeg', '.png', '.bmp', '.tiff'}:
                return self._load_image_file(file_path)
            else:
                logger.error(f"Unsupported file format: {file_ext}")
                return None
                
        except Exception as e:
            logger.error(f"Error loading image from {file_path}: {str(e)}")
            return None
    
    def _load_image_file(self, file_path: str) -> Optional[np.ndarray]:
        """Load image from image file"""
        try:
            # Load image using OpenCV
            image = cv2.imread(file_path)
            if image is None:
                logger.error(f"Failed to load image: {file_path}")
                return None
            
            # Convert BGR to RGB
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            return image
            
        except Exception as e:
            logger.error(f"Error loading image file: {str(e)}")
            return None
    
    def _load_pdf(self, file_path: str) -> Optional[np.ndarray]:
        """Load first page of PDF as image"""
        try:
            # Open PDF
            pdf_document = fitz.open(file_path)
            if len(pdf_document) == 0:
                logger.error("PDF has no pages")
                return None
            
            # Get first page
            page = pdf_document[0]
            
            # Convert page to image
            mat = fitz.Matrix(2.0, 2.0)  # Scale factor for better quality
            pix = page.get_pixmap(matrix=mat)
            
            # Convert to PIL Image
            img_data = pix.tobytes("png")
            pil_image = Image.open(io.BytesIO(img_data))
            
            # Convert to numpy array
            image = np.array(pil_image)
            
            # Convert RGBA to RGB if necessary
            if image.shape[2] == 4:
                image = cv2.cvtColor(image, cv2.COLOR_RGBA2RGB)
            
            pdf_document.close()
            return image
            
        except Exception as e:
            logger.error(f"Error loading PDF: {str(e)}")
            return None
    
    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """
        Preprocess image for detection
        
        Args:
            image: Input image as numpy array
            
        Returns:
            np.ndarray: Preprocessed image
        """
        try:
            # Step 1: Resize image
            resized = self._resize_image(image)
            
            # Step 2: Enhance image quality
            enhanced = self._enhance_image(resized)
            
            # Step 3: Normalize pixel values
            normalized = enhanced.astype(np.float32) / 255.0
            
            return normalized
            
        except Exception as e:
            logger.error(f"Error preprocessing image: {str(e)}")
            return image
    
    def _resize_image(self, image: np.ndarray) -> np.ndarray:
        """Resize image while maintaining aspect ratio"""
        try:
            height, width = image.shape[:2]
            
            # Calculate scaling factor
            scale = min(self.max_image_size[0] / width, self.max_image_size[1] / height)
            
            if scale < 1:
                # Resize if image is too large
                new_width = int(width * scale)
                new_height = int(height * scale)
                resized = cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_AREA)
            else:
                resized = image
            
            return resized
            
        except Exception as e:
            logger.error(f"Error resizing image: {str(e)}")
            return image
    
    def _enhance_image(self, image: np.ndarray) -> np.ndarray:
        """Enhance image quality for better detection"""
        try:
            # Convert to grayscale for processing
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            else:
                gray = image
            
            # Apply histogram equalization
            enhanced = cv2.equalizeHist(gray)
            
            # Apply Gaussian blur to reduce noise
            blurred = cv2.GaussianBlur(enhanced, (3, 3), 0)
            
            # Apply unsharp masking for edge enhancement
            gaussian = cv2.GaussianBlur(blurred, (0, 0), 2.0)
            unsharp_mask = cv2.addWeighted(blurred, 1.5, gaussian, -0.5, 0)
            
            # Convert back to RGB if original was RGB
            if len(image.shape) == 3:
                enhanced_rgb = cv2.cvtColor(unsharp_mask, cv2.COLOR_GRAY2RGB)
                return enhanced_rgb
            else:
                return unsharp_mask
                
        except Exception as e:
            logger.error(f"Error enhancing image: {str(e)}")
            return image
    
    def extract_text_regions(self, image: np.ndarray) -> List[np.ndarray]:
        """
        Extract text regions from certificate image
        
        Args:
            image: Input image
            
        Returns:
            List[np.ndarray]: List of text region images
        """
        try:
            # Convert to grayscale
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            else:
                gray = image
            
            # Apply threshold to get binary image
            _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
            
            # Find contours
            contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            text_regions = []
            
            for contour in contours:
                # Get bounding rectangle
                x, y, w, h = cv2.boundingRect(contour)
                
                # Filter by size (remove very small or very large regions)
                if 50 < w < image.shape[1] // 2 and 20 < h < image.shape[0] // 2:
                    # Extract region
                    region = image[y:y+h, x:x+w]
                    text_regions.append(region)
            
            return text_regions
            
        except Exception as e:
            logger.error(f"Error extracting text regions: {str(e)}")
            return []
    
    def detect_edges(self, image: np.ndarray) -> np.ndarray:
        """
        Detect edges in the image
        
        Args:
            image: Input image
            
        Returns:
            np.ndarray: Edge map
        """
        try:
            # Convert to grayscale
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            else:
                gray = image
            
            # Apply Canny edge detection
            edges = cv2.Canny(gray, 50, 150)
            
            return edges
            
        except Exception as e:
            logger.error(f"Error detecting edges: {str(e)}")
            return np.zeros_like(image)
    
    def remove_background(self, image: np.ndarray) -> np.ndarray:
        """
        Remove background from certificate image
        
        Args:
            image: Input image
            
        Returns:
            np.ndarray: Image with background removed
        """
        try:
            # Convert to grayscale
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            else:
                gray = image
            
            # Apply threshold to separate foreground from background
            _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            # Apply morphological operations to clean up
            kernel = np.ones((3, 3), np.uint8)
            cleaned = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
            
            # Create mask
            mask = cleaned / 255.0
            
            # Apply mask to original image
            if len(image.shape) == 3:
                result = image * mask[:, :, np.newaxis]
            else:
                result = image * mask
            
            return result.astype(np.uint8)
            
        except Exception as e:
            logger.error(f"Error removing background: {str(e)}")
            return image
    
    def save_image(self, image: np.ndarray, file_path: str) -> bool:
        """
        Save image to file
        
        Args:
            image: Image to save
            file_path: Path to save the image
            
        Returns:
            bool: True if saved successfully
        """
        try:
            # Ensure directory exists
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            # Convert to uint8 if necessary
            if image.dtype != np.uint8:
                if image.max() <= 1.0:
                    image = (image * 255).astype(np.uint8)
                else:
                    image = image.astype(np.uint8)
            
            # Convert RGB to BGR for OpenCV
            if len(image.shape) == 3 and image.shape[2] == 3:
                image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
            
            # Save image
            cv2.imwrite(file_path, image)
            return True
            
        except Exception as e:
            logger.error(f"Error saving image: {str(e)}")
            return False
    
    def get_image_info(self, image: np.ndarray) -> dict:
        """
        Get information about the image
        
        Args:
            image: Input image
            
        Returns:
            dict: Image information
        """
        try:
            info = {
                'shape': image.shape,
                'dtype': str(image.dtype),
                'min_value': float(image.min()),
                'max_value': float(image.max()),
                'mean_value': float(image.mean()),
                'std_value': float(image.std())
            }
            
            if len(image.shape) == 3:
                info['channels'] = image.shape[2]
            else:
                info['channels'] = 1
            
            return info
            
        except Exception as e:
            logger.error(f"Error getting image info: {str(e)}")
            return {}
