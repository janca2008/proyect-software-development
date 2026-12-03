import os
import uuid
from pathlib import Path

from dotenv import load_dotenv
from fastapi import UploadFile

from exceptions import BusinessError

BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

STORAGE_BACKEND = os.getenv("STORAGE_BACKEND", "local").strip().lower()
IMAGES_DIR = Path(os.getenv("IMAGES_DIR") or BASE_DIR / "images")
if not IMAGES_DIR.is_absolute():
    IMAGES_DIR = BASE_DIR / IMAGES_DIR
IMAGES_URL = "/images"
MAX_BYTES = 2 * 1024 * 1024  # 2 MB
ALLOWED_FOLDERS = {"products"}

IMAGES_DIR.mkdir(parents=True, exist_ok=True)


def _detect_type(content: bytes) -> tuple[str, str] | None:
    """Devuelve (extensión, content-type) según los primeros bytes del archivo."""
    if content.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png", "image/png"
    if content.startswith(b"\xff\xd8\xff"):
        return "jpg", "image/jpeg"
    if content[:4] == b"RIFF" and content[8:12] == b"WEBP":
        return "webp", "image/webp"
    return None


def _supabase():
    from supabase import create_client
    return create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_SERVICE_KEY"])


def save_image(file: UploadFile, folder: str = "products") -> str:
    """Valida la imagen y devuelve la URL pública donde quedó almacenada."""
    if folder not in ALLOWED_FOLDERS:
        raise BusinessError("Carpeta no permitida", 400, "image")
    content = file.file.read()
    if not content:
        raise BusinessError("El archivo está vacío", 400, "image")
    if len(content) > MAX_BYTES:
        raise BusinessError("La imagen supera el máximo de 2 MB", 400, "image")
    detected = _detect_type(content)
    if detected is None:
        raise BusinessError("Formato no permitido. Usa JPG, PNG o WEBP", 400, "image")
    extension, content_type = detected
    file_name = f"{folder}_{uuid.uuid4().hex}.{extension}"

    if STORAGE_BACKEND == "supabase":
        try:
            bucket = os.environ["SUPABASE_BUCKET"]
            path = f"{folder}/{file_name}"
            client = _supabase()
            client.storage.from_(bucket).upload(path, content, {"content-type": content_type})
            return client.storage.from_(bucket).get_public_url(path)
        except Exception as exc:  # credenciales, red o bucket inexistente
            raise BusinessError(f"No se pudo subir la imagen a Supabase: {exc}", 502, "image")

    folder_path = IMAGES_DIR / folder
    folder_path.mkdir(parents=True, exist_ok=True)
    (folder_path / file_name).write_bytes(content)
    return f"{IMAGES_URL}/{folder}/{file_name}"