export const DEFAULT_COVER = '/default-cover.svg'
export const DEFAULT_SONG_COVER = '/default-song-cover.svg'
export const DEFAULT_ALBUM_COVER = '/default-album-cover.svg'

export function getCoverUrl(url, variant = 'album') {
  if (url) return url
  return variant === 'song' ? DEFAULT_SONG_COVER : DEFAULT_ALBUM_COVER
}

export function formatDuration(seconds) {
  if (!seconds) return '0:00'
  const m = Math.floor(seconds / 60)
  const s = Math.floor(seconds % 60)
  return `${m}:${s.toString().padStart(2, '0')}`
}
