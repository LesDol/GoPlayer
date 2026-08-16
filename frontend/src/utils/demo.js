export const DEMO_TITLES = [
  'Time',
  'Money',
  'Wish You Were Here',
  'Come Together',
  'Paranoid Android',
  'No Surprises',
  'Smells Like Teen Spirit',
]

export function demoTitle(title) {
  return DEMO_TITLES.includes(title) ? `${title} (Пример)` : title
}
