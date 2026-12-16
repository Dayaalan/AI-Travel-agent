const rupees = new Intl.NumberFormat('en-IN', {
  style: 'currency',
  currency: 'INR',
  maximumFractionDigits: 0,
})

export const money = (amount) => rupees.format(amount)

export const count = (number, word) => `${number} ${word}${number === 1 ? '' : 's'}`

export const mapsLink = (...words) =>
  `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(words.join(' '))}`

export const scrollTo = (element) => {
  const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  element?.scrollIntoView({ behavior: still ? 'auto' : 'smooth', block: 'start' })
}
