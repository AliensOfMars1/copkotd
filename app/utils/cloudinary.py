"""
Cloudinary helper functions for image upload and deletion.
"""
import os
import cloudinary
import cloudinary.uploader
import cloudinary.api
from flask import current_app


def init_cloudinary(app):
    """Initialize Cloudinary with credentials from environment."""
    cloudinary.config(
        cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
        api_key=os.getenv("CLOUDINARY_API_KEY"),
        api_secret=os.getenv("CLOUDINARY_API_SECRET"),
        secure=True,
    )


def upload_image(file, folder="kotd", public_id=None):
    """
    Upload a file object to Cloudinary.
    Returns dict with url, public_id, format, bytes.
    Raises cloudinary exceptions on failure.
    """
    options = {
        "folder": folder,
        "resource_type": "image",
        "overwrite": False,
    }
    if public_id:
        options["public_id"] = public_id

    result = cloudinary.uploader.upload(file, **options)
    return {
        "url": result["secure_url"],
        "public_id": result["public_id"],
        "format": result["format"],
        "bytes": result["bytes"],
    }


def delete_image(public_id):
    """Delete an image from Cloudinary by its public_id."""
    try:
        result = cloudinary.uploader.destroy(public_id)
        return result.get("result") == "ok"
    except Exception as e:
        print(f"[cloudinary] Delete error: {e}")
        return False




def upload_raw_file(file, folder="kotd"):
    """Upload a non-image file (PDF, PPTX, MP3, etc.) to Cloudinary."""
    original_filename = file.filename
    _, extension = os.path.splitext(original_filename)
    
    # Sanitize the filename to prevent issues with special characters
    base_name = original_filename.replace(" ", "_").rsplit(".", 1)[0]
    # Keep only alphanumeric chars and underscores to be safe
    safe_name = "".join(c for c in base_name if c.isalnum() or c in "_-")
    public_id = f"{safe_name}{extension}"

    options = {
        "folder": folder,
        "resource_type": "raw", 
        "public_id": public_id, 
    }
    
    result = cloudinary.uploader.upload(file, **options)
    
    # Return the data we need, safely handling missing keys
    return {
        "url": result.get("secure_url"),
        "public_id": result.get("public_id"),
        # Raw files don't always have 'format' in the response,
        # so we fallback to the extension we got from the filename
        "format": result.get("format", extension.replace(".", "").upper()),
    }

def delete_raw_file(public_id):
    """Delete a raw file from Cloudinary."""
    try:
        result = cloudinary.uploader.destroy(public_id, resource_type="raw")
        return result.get("result") == "ok"
    except Exception as e:
        print(f"[cloudinary] Raw delete error: {e}")
        return False    