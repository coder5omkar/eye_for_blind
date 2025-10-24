import torch
from transformers import BlipProcessor, BlipForConditionalGeneration
from PIL import Image
import base64
from io import BytesIO
import requests
import os

class BLIPCaptionGenerator:
    def __init__(self, model_size="base"):
        """
        Initialize BLIP model for image captioning
        
        Args:
            model_size: "base" or "large"
        """
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"Using device: {self.device}")
        
        # Model configurations
        model_configs = {
            "base": "Salesforce/blip-image-captioning-base",
            "large": "Salesforce/blip-image-captioning-large"
        }
        
        model_name = model_configs.get(model_size, "Salesforce/blip-image-captioning-base")
        
        print("Loading BLIP processor...")
        self.processor = BlipProcessor.from_pretrained(model_name)
        
        print("Loading BLIP model... (this may take a few minutes for first time)")
        self.model = BlipForConditionalGeneration.from_pretrained(model_name)
        self.model = self.model.to(self.device)
        self.model.eval()
        
        print("BLIP model loaded successfully!")
    
    def load_image(self, image_source):
        """Load image from various sources"""
        try:
            if isinstance(image_source, str):
                # From URL
                if image_source.startswith('http'):
                    response = requests.get(image_source, timeout=10)
                    image = Image.open(BytesIO(response.content))
                
                # From file path
                elif os.path.exists(image_source):
                    image = Image.open(image_source)
                
                # From base64
                elif image_source.startswith('data:image'):
                    image_data = image_source.split(',')[1]
                    image = Image.open(BytesIO(base64.b64decode(image_data)))
                
                else:
                    raise ValueError("Invalid image source")
            
            # Already PIL Image
            elif isinstance(image_source, Image.Image):
                image = image_source
            
            else:
                raise ValueError("Unsupported image source type")
            
            return image.convert('RGB')
            
        except Exception as e:
            raise ValueError(f"Error loading image: {str(e)}")
    
    def generate_caption(self, image_source, max_length=50, num_beams=5, temperature=1.0):
        """
        Generate caption for image
        
        Args:
            image_source: file path, URL, base64, or PIL Image
            max_length: maximum caption length
            num_beams: beam search size
            temperature: creativity factor (0.1-2.0)
        """
        try:
            # Load and validate image
            image = self.load_image(image_source)
            
            # Process image
            inputs = self.processor(image, return_tensors="pt").to(self.device)
            
            # Generate caption
            with torch.no_grad():
                if num_beams > 1:
                    # Beam search for better quality
                    outputs = self.model.generate(
                        **inputs,
                        max_length=max_length,
                        num_beams=num_beams,
                        temperature=temperature,
                        early_stopping=True,
                        num_return_sequences=1,
                        do_sample=(temperature != 1.0)
                    )
                else:
                    # Greedy decoding for speed
                    outputs = self.model.generate(
                        **inputs,
                        max_length=max_length,
                        do_sample=True,
                        temperature=temperature,
                        top_p=0.9,
                        num_return_sequences=1
                    )
            
            # Decode caption
            caption = self.processor.decode(outputs[0], skip_special_tokens=True)
            
            # Clean up caption
            caption = self.clean_caption(caption)
            
            return {
                'success': True,
                'caption': caption,
                'image_size': image.size
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'caption': None
            }
    
    def generate_detailed_caption(self, image_source, context=None):
        """
        Generate more detailed caption with optional context
        """
        try:
            image = self.load_image(image_source)
            inputs = self.processor(image, return_tensors="pt").to(self.device)
            
            # Add context if provided
            if context:
                inputs.update(self.processor(text=context, return_tensors="pt").to(self.device))
            
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_length=100,
                    num_beams=7,
                    temperature=0.7,
                    early_stopping=True
                )
            
            caption = self.processor.decode(outputs[0], skip_special_tokens=True)
            caption = self.clean_caption(caption)
            
            return {
                'success': True,
                'caption': caption,
                'context_used': context is not None
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def clean_caption(self, caption):
        """Clean and format the generated caption"""
        # Capitalize first letter
        caption = caption.strip().capitalize()
        
        # Ensure it ends with proper punctuation
        if not caption.endswith(('.', '!', '?')):
            caption += '.'
        
        return caption
    
    def get_model_info(self):
        """Get information about the loaded model"""
        return {
            'model_name': 'BLIP Image Captioning',
            'model_size': f"{sum(p.numel() for p in self.model.parameters()):,} parameters",
            'device': str(self.device),
            'processor': type(self.processor).__name__,
            'model_class': type(self.model).__name__
        }