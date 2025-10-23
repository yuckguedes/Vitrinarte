import os
import cloudinary
import cloudinary.uploader

cloudinary.config(
    
  cloud_name=os.environ.get('CLOUDINARY_CLOUD_NAME', 'FALLBACK_CLOUDINARY_NAME'),
  api_key=os.environ.get('CLOUDINARY_API_KEY'), # CRÍTICO! Não use fallback aqui
  api_secret=os.environ.get('CLOUDINARY_API_SECRET') # CRÍTICO! Não use fallback aqui
)
