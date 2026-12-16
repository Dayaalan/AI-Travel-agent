import { useCallback, useEffect, useRef, useState } from 'react'
import { createPlan } from './api.js'
import Photo from './components/Photo.jsx'
import PlanView from './components/PlanView.jsx'
import TripForm from './components/TripForm.jsx'
import { count, money, scrollTo } from './format.js'

const EXAMPLES = [
  { start: 'Chennai', destination: 'Goa', days: 3, travellers: 1, budget: 20000 },
  { start: 'Bengaluru', destination: 'Hampi', days: 2, travellers: 2, budget: 12000 },
  { start: 'Delhi', destination: 'Jaipur', days: 3, travellers: 2, budget: 25000 },
  { start: 'Chennai', destination: 'Ooty', days: 3, travellers: 2, budget: 18000 },
]

function Loading({ trip }) {
  return (
    <div className="loading" role="status">
      <div className="track" aria-hidden="true">
        <div className="runner">
          <span />
        </div>
      </div>
      <div className="stations" aria-hidden="true">
        <span>{trip.start}</span>
        <span>{trip.destination}</span>
      </div>
      <p>Planning your trip. This can take up to a minute.</p>
    </div>
  )
}

export default function App() {
  const [preset, setPreset] = useState({ ...EXAMPLES[0], key: 0 })
  const [request, setRequest] = useState({ status: 'idle' })
  const results = useRef(null)

  const planTrip = useCallback(async (trip) => {
    setRequest({ status: 'loading', trip })
    try {
      const plan = await createPlan(trip)
      setRequest({ status: 'done', trip, plan, id: Date.now() })
    } catch (error) {
      setRequest({ status: 'error', trip, message: error.message })
    }
  }, [])

  useEffect(() => {
    if (request.status !== 'idle') scrollTo(results.current)
  }, [request.status])

  const fillForm = (example) => {
    setPreset({ ...example, key: Date.now() })
    setRequest({ status: 'idle' })
    scrollTo(document.getElementById('trip-form'))
  }

  const featured = request.trip?.destination ?? preset.destination

  return (
    <>
      <header className="hero">
        <div className="wrap">
          <p className="brand">AI Travel Agent</p>
          <div>
            <h1>Plan a trip that fits your budget</h1>
            <p>
              Say where you are going and what you can spend. Get a day-by-day plan with costs,
              places to see and somewhere to stay.
            </p>
          </div>
          <div className="featured">
            <Photo key={featured} query={`${featured} tourism`} name={featured} size={960} />
            <p>{featured}</p>
          </div>
        </div>
      </header>

      <main className="wrap">
        <TripForm
          key={preset.key}
          initial={preset}
          busy={request.status === 'loading'}
          onSubmit={planTrip}
        />

        <div ref={results} className="results" data-status={request.status}>
          {request.status === 'loading' && <Loading trip={request.trip} />}
          {request.status === 'error' && (
            <p className="error" role="alert">
              {request.message}
            </p>
          )}
          {request.status === 'done' && (
            <PlanView key={request.id} trip={request.trip} plan={request.plan} />
          )}
        </div>

        {(request.status === 'idle' || request.status === 'error') && (
          <section aria-labelledby="examples-title">
            <h3 id="examples-title">Start from an example</h3>
            <ul className="examples">
              {EXAMPLES.map((example) => (
                <li key={example.destination}>
                  <Photo query={`${example.destination} tourism`} name={example.destination} />
                  <button type="button" onClick={() => fillForm(example)}>
                    <strong>{example.destination}</strong>
                    <span>
                      From {example.start}, {count(example.days, 'day')} for{' '}
                      {money(example.budget)}
                    </span>
                  </button>
                </li>
              ))}
            </ul>
          </section>
        )}
      </main>

      <footer className="wrap">
        Plans and prices are AI estimates, so check them before you book. Photos come from Wikipedia;
        select a photo credit to see its source.
      </footer>
    </>
  )
}
