import os
import io
import base64
import numpy as np
from PIL import Image
from typing import Any
from google import genai
from google.genai import types

class TechDraw:
    """
    Analyze technical drawings using Gemini models.
    """
    def __init__(
            self,
            thinking_level: str = "high",
            model: str = "gemini-3-flash-preview",
            media_resolution: Any = types.MediaResolution.MEDIA_RESOLUTION_HIGH,
            ):
        """
        Initialize the TechDraw agent.

        Args:
            thinking_level: level of reasoning ("low", "medium", "high")
            model: Gemini model to use
            media_resolution: resolution for media content
        """
        self.client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        self.config = types.GenerateContentConfig( 
            thinking_config=types.ThinkingConfig(
            thinking_level=thinking_level,
            include_thoughts=True
            ),
            media_resolution=media_resolution
        )
        self.model = model

    @staticmethod
    def _input(attached: str | np.ndarray):
        if isinstance(attached, str) and os.path.exists(attached):
            file_ext = os.path.splitext(attached)[1].lower()
            if file_ext == '.pdf':
                mime_type = "application/pdf"
            elif file_ext in ['.png', '.jpg', '.jpeg', '.gif', '.webp']:
                if file_ext == '.png':
                    mime_type = "image/png"
                elif file_ext in ['.jpg', '.jpeg']:
                    mime_type = "image/jpeg"
                elif file_ext == '.gif':
                    mime_type = "image/gif"
                elif file_ext == '.webp':
                    mime_type = "image/webp"
            else:
                raise ValueError(f"Unsupported file type: {file_ext}")
            
            with open(attached, "rb") as f:
                return types.Part.from_bytes(data=f.read(), mime_type=mime_type)
        if isinstance(attached, np.ndarray):
            if attached.shape[-1] == 3:
                pass
            img = Image.fromarray(attached)
            img_bytes = io.BytesIO()
            img.save(img_bytes, format='PNG')
            return types.Part.from_bytes(
                data=img_bytes.getvalue(),
                mime_type="image/png"
            )

    def invoke(self, query: str, attached: str | np.ndarray):
        """
        Answer a User query using a technical drawing as context.
        
        Args:
            query: the user query
            attached: image file path or numpy array of the technical drawing
        """
        draw = self._input(attached)
        response = self.client.models.generate_content(
            model=self.model,
            contents=[draw, query],
            config=self.config
        )
        return response
