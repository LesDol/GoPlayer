import io
import re
from datetime import datetime

from django.core.files.base import ContentFile
from PIL import Image

from .musicbrainz import enrich_metadata


def _get_tag(audio, *keys):
    for key in keys:
        value = audio.get(key)
        if value:
            if isinstance(value, (list, tuple)):
                value = value[0]
            if hasattr(value, 'text') and value.text:
                return str(value.text).strip()
            if isinstance(value, str) and value.strip():
                return value.strip()
    return None


def _parse_year(value):
    if not value:
        return None
    match = re.search(r'(\d{4})', str(value))
    if match:
        year = int(match.group(1))
        if 1900 <= year <= datetime.now().year + 1:
            return year
    return None


def _extract_cover(audio):
    try:
        if hasattr(audio, 'pictures') and audio.pictures:
            pic = audio.pictures[0]
            return pic.data
        if hasattr(audio, 'tags'):
            tags = audio.tags
            if tags:
                for key in ('APIC:', 'APIC:cover', 'covr'):
                    frame = tags.get(key) if hasattr(tags, 'get') else None
                    if frame:
                        data = getattr(frame, 'data', None) or getattr(frame, 'image', None)
                        if data:
                            return data
    except Exception:
        pass
    return None


def _save_cover_image(cover_data):
    if not cover_data:
        return None
    try:
        img = Image.open(io.BytesIO(cover_data))
        if img.mode in ('RGBA', 'P'):
            img = img.convert('RGB')
        buf = io.BytesIO()
        img.save(buf, format='JPEG', quality=85)
        return ContentFile(buf.getvalue(), name='cover.jpg')
    except Exception:
        return None


def extract_metadata(uploaded_file):
    """Извлекает метаданные из аудиофайла."""
    from mutagen import File as MutagenFile

    result = {
        'title': None,
        'artist': None,
        'album': None,
        'year': None,
        'genre': None,
        'duration': None,
        'cover': None,
    }

    uploaded_file.seek(0)
    audio = MutagenFile(uploaded_file)
    if audio is None:
        uploaded_file.seek(0)
        return result

    result['title'] = _get_tag(audio, 'TIT2', 'TITLE', '\xa9nam', 'title')
    result['artist'] = _get_tag(audio, 'TPE1', 'ARTIST', '\xa9ART', 'artist')
    result['album'] = _get_tag(audio, 'TALB', 'ALBUM', '\xa9alb', 'album')
    result['genre'] = _get_tag(audio, 'TCON', 'GENRE', '\xa9gen', 'genre')
    result['year'] = _parse_year(_get_tag(audio, 'TDRC', 'DATE', '\xa9day', 'year', 'date'))

    if hasattr(audio, 'info') and audio.info:
        length = getattr(audio.info, 'length', None)
        if length:
            result['duration'] = int(length)

    cover_data = _extract_cover(audio)
    result['cover'] = _save_cover_image(cover_data)

    uploaded_file.seek(0)

    if result.get('title') or result.get('artist'):
        try:
            enrich_metadata(result)
        except Exception:
            pass

    return result
