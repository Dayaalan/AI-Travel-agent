import { useEffect, useState } from 'react'

// Free photos from Wikipedia: no API key needed.
const cache = new Map()

// Words too common to prove that an article is about the right place.
const GENERIC = new Set(
  ('the and old new near north south central beach fort temple church lake park palace ' +
    'market museum falls hill hills city island national house view point tourism area road').split(' '),
)

// Lower case words without accents, ignoring very short ones.
const words = (text) =>
  text
    .normalize('NFD')
    .replace(/\p{M}/gu, '')
    .toLowerCase()
    .split(/[^a-z0-9]+/)
    .filter((word) => word.length > 2)

// Is the article about this place? `town` is the destination: sharing only that
// (or a word like "palace") is not enough.
function matches(title, name, town) {
  const wanted = words(name)
  const distinctive = wanted.filter((word) => !GENERIC.has(word) && !words(town).includes(word))
  const found = new Set(words(title))
  return distinctive.length > 0
    ? distinctive.some((word) => found.has(word))
    : wanted.length > 0 && wanted.every((word) => found.has(word))
}

async function search(query, name, town, size) {
  const params = new URLSearchParams({
    action: 'query',
    format: 'json',
    origin: '*',
    generator: 'search',
    gsrsearch: query,
    gsrlimit: '5',
    prop: 'pageimages|info',
    piprop: 'thumbnail',
    pithumbsize: String(size),
    inprop: 'url',
  })
  const response = await fetch(`https://en.wikipedia.org/w/api.php?${params}`)
  if (!response.ok) throw new Error('Photo search failed')
  const data = await response.json()
  const page = Object.values(data.query?.pages ?? {})
    .sort((a, b) => a.index - b.index)
    .find(
      ({ title, thumbnail }) =>
        thumbnail &&
        !/\.svg|locator|_map[_.]|logo|flag_of/i.test(thumbnail.source) &&
        matches(title, name, town),
    )
  return page ? { src: page.thumbnail.source, page: page.fullurl } : null
}

function findPhoto(query, name, town, size) {
  const key = `${query}|${size}`
  if (!cache.has(key)) {
    cache.set(
      key,
      search(query, name, town, size).catch(() => {
        cache.delete(key) // allow another try later
        return null
      }),
    )
  }
  return cache.get(key)
}

/**
 * A photo of `name`. The box keeps its size while loading, so the page never jumps.
 * Render with a `key` that changes when the place changes.
 */
export default function Photo({
  query,
  name,
  town = '',
  size = 500,
  caption = 'Wikipedia',
  eager = false,
}) {
  const [photo, setPhoto] = useState(undefined) // undefined: searching, null: none found

  useEffect(() => {
    let active = true
    findPhoto(query, name, town, size).then((found) => active && setPhoto(found))
    return () => {
      active = false
    }
  }, [query, name, town, size])

  return (
    <figure className="photo" data-state={photo === undefined ? 'loading' : photo ? 'ready' : 'none'}>
      {photo ? (
        <>
          <img
            src={photo.src}
            alt={name}
            loading={eager ? 'eager' : 'lazy'}
            decoding="async"
            onError={() => setPhoto(null)}
          />
          <figcaption>
            <a href={photo.page} target="_blank" rel="noreferrer">
              {caption}
            </a>
          </figcaption>
        </>
      ) : (
        photo === null && <span className="photo-none">No photo of {name} yet</span>
      )}
    </figure>
  )
}
