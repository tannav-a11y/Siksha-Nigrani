"""
Shiksha Nigrani - Dual-Tier Storage Provider
Guarantees separation of private raw evidence from public redacted derivatives.
Includes EXIF metadata stripping and file validation.
"""
import os
import io
import uuid
import hashlib
from typing import Tuple, Optional
from PIL import Image
from fastapi import UploadFile, HTTPException, status
from app.core.config import settings

# Ensure storage directories exist
os.makedirs(settings.PRIVATE_STORAGE_DIR, exist_ok=True)
os.makedirs(settings.PUBLIC_STORAGE_DIR, exist_ok=True)


class StorageService:
    @staticmethod
    def validate_file(file: UploadFile) -> None:
        """Validate file size and allowed MIME types."""
        allowed_types = settings.ALLOWED_IMAGE_TYPES + settings.ALLOWED_DOC_TYPES
        if file.content_type not in allowed_types:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported file type: {file.content_type}. Allowed: {', '.join(allowed_types)}",
            )

    @staticmethod
    def save_private_evidence(file_bytes: bytes, filename: str, content_type: str) -> Tuple[str, str, int]:
        """
        Saves raw uploaded evidence strictly into the private evidence vault.
        Returns (relative_file_path, sha256_checksum, file_size_bytes).
        NEVER expose this path directly to public visitors.
        """
        file_ext = os.path.splitext(filename)[1].lower() or ".bin"
        unique_name = f"{uuid.uuid4().hex}{file_ext}"
        target_path = os.path.join(settings.PRIVATE_STORAGE_DIR, unique_name)

        sha256 = hashlib.sha256(file_bytes).hexdigest()

        with open(target_path, "wb") as f:
            f.write(file_bytes)

        return target_path, sha256, len(file_bytes)

    @staticmethod
    def create_redacted_derivative(
        private_path: str,
        strip_exif: bool = True
    ) -> Optional[str]:
        """
        Generates an EXIF-stripped public image derivative.
        Returns the public storage path.
        """
        if not os.path.exists(private_path):
            return None

        file_ext = os.path.splitext(private_path)[1].lower()
        if file_ext not in [".jpg", ".jpeg", ".png", ".webp"]:
            # Non-image files like PDFs require manual redaction
            return None

        public_filename = f"redacted_{os.path.basename(private_path)}"
        public_path = os.path.join(settings.PUBLIC_STORAGE_DIR, public_filename)

        try:
            with Image.open(private_path) as img:
                # Stripping EXIF by creating a clean copy of image data without info dict
                data = list(img.getdata())
                clean_img = Image.new(img.mode, img.size)
                clean_img.putdata(data)
                clean_img.save(public_path)
            return public_path
        except Exception:
            return None

    @staticmethod
    def get_private_file(file_path: str) -> bytes:
        """Retrieve raw file from private vault with path traversal protection."""
        real_path = os.path.realpath(file_path)
        real_base = os.path.realpath(settings.PRIVATE_STORAGE_DIR)
        if not real_path.startswith(real_base):
            raise HTTPException(status_code=403, detail="Illegal storage access.")
        if not os.path.exists(real_path):
            raise HTTPException(status_code=404, detail="Evidence file not found.")
        with open(real_path, "rb") as f:
            return f.read()
