import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request

USER_AGENT = 'GoPlayer/1.0 (https://github.com/goplayer)'
_last_request = 0.0


def _rate_limit():
    global _last_request
    elapsed = time.time() - _last_request
    if elapsed < 1.1:
        time.sleep(1.1 - elapsed)
    _last_request = time.time()


def _mb_get(path, params=None):
    _rate_limit()
    params = params or {}
    params['fmt'] = 'json'
    url = f'https://musicbrainz.org/ws/2/{path}?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={'User-Agent': USER_AGENT, 'Accept': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            return json.loads(resp.read().decode())
    except (urllib.error.URLError, json.JSONDecodeError, TimeoutError):
        return None


def _normalize_genre(tag):
    tag = tag.strip()
    if not tag:
        return None
    # Убираем префиксы вроде "rock" -> "Rock"
    tag = tag.split(',')[0].split(';')[0].strip()
    if len(tag) > 40:
        tag = tag[:40]
    return tag[0].upper() + tag[1:] if tag else None


def _pick_genre_from_tags(tags):
    if not tags:
        return None
    sorted_tags = sorted(tags, key=lambda t: t.get('count', 0), reverse=True)
    for tag in sorted_tags:
        name = tag.get('name') if isinstance(tag, dict) else str(tag)
        genre = _normalize_genre(name)
        if genre and genre.lower() not in ('favorites', 'seen live', 'all'):
            return genre
    return None


def lookup_external_metadata(title=None, artist=None, album=None):
    """
    Определяет жанр и год через MusicBrainz (как делают многие плееры).
    Используется, если в файле нет тегов.
    """
    result = {'genre': None, 'year': None}
    if not title and not artist:
        return result

    query_parts = []
    if artist:
        query_parts.append(f'artist:"{artist}"')
    if title:
        query_parts.append(f'recording:"{title}"')
    if album:
        query_parts.append(f'release:"{album}"')

    search = _mb_get('recording', {'query': ' AND '.join(query_parts), 'limit': 1})
    if not search or not search.get('recordings'):
        if artist:
            return _lookup_artist_genre(artist)
        return result

    recording = search['recordings'][0]
    mbid = recording.get('id')
    if not recording.get('releases'):
        year_match = None
    else:
        date = recording['releases'][0].get('date', '')
        year_match = re.search(r'(\d{4})', date)
        result['year'] = int(year_match.group(1)) if year_match else None

    if mbid:
        detail = _mb_get(f'recording/{mbid}', {'inc': 'tags+artist-tags+releases'})
        if detail:
            genre = _pick_genre_from_tags(detail.get('tags', []))
            if not genre and detail.get('artist-credit'):
                for ac in detail['artist-credit']:
                    artist_tags = ac.get('artist', {}).get('tags', [])
                    genre = _pick_genre_from_tags(artist_tags)
                    if genre:
                        break
            result['genre'] = genre
            if not result['year'] and detail.get('releases'):
                date = detail['releases'][0].get('date', '')
                year_match = re.search(r'(\d{4})', date)
                if year_match:
                    result['year'] = int(year_match.group(1))

    return result


def _lookup_artist_genre(artist_name):
    result = {'genre': None, 'year': None}
    search = _mb_get('artist', {'query': f'artist:"{artist_name}"', 'limit': 1})
    if not search or not search.get('artists'):
        return result
    mbid = search['artists'][0].get('id')
    if mbid:
        detail = _mb_get(f'artist/{mbid}', {'inc': 'tags'})
        if detail:
            result['genre'] = _pick_genre_from_tags(detail.get('tags', []))
    return result


def enrich_metadata(meta):
    """Дополняет метаданные из MusicBrainz, если чего-то не хватает."""
    needs_lookup = not meta.get('genre') or not meta.get('year')
    if not needs_lookup:
        return meta

    external = lookup_external_metadata(
        title=meta.get('title'),
        artist=meta.get('artist'),
        album=meta.get('album'),
    )
    if not meta.get('genre') and external.get('genre'):
        meta['genre'] = external['genre']
    if not meta.get('year') and external.get('year'):
        meta['year'] = external['year']
    meta['genre_source'] = 'musicbrainz' if external.get('genre') else meta.get('genre_source')
    return meta
