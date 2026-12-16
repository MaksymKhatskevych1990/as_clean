export const siteUrl = (import.meta.env.VITE_SITE_URL || 'https://asclean.dp.ua').replace(/\/$/, '')

export function absoluteUrl(path: string) {
  if (!path) return ''
  if (/^https?:\/\//.test(path)) return path
  return `${siteUrl}/${path.replace(/^\//, '')}`
}
