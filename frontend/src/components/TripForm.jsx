import { memo, useState } from 'react'

// Typing only re-renders this form, never the plan below it.
function TripForm({ initial, busy, onSubmit }) {
  const [trip, setTrip] = useState(initial)

  const field = (name) => ({
    id: name,
    name,
    value: trip[name],
    required: true,
    onChange: (event) => setTrip({ ...trip, [name]: event.target.value }),
  })

  const submit = (event) => {
    event.preventDefault()
    onSubmit({
      start: trip.start.trim(),
      destination: trip.destination.trim(),
      days: Number(trip.days),
      travellers: Number(trip.travellers),
      budget: Number(trip.budget),
    })
  }

  return (
    <form id="trip-form" className="trip-form" onSubmit={submit}>
      <label className="wide">
        From
        <input {...field('start')} pattern=".*\S.*" autoComplete="off" />
      </label>
      <label className="wide">
        To
        <input {...field('destination')} pattern=".*\S.*" autoComplete="off" />
      </label>
      <label>
        Days
        <input {...field('days')} type="number" min="1" max="30" />
      </label>
      <label>
        Travellers
        <input {...field('travellers')} type="number" min="1" max="20" />
      </label>
      <label className="wide">
        Total budget (₹)
        <input {...field('budget')} type="number" min="1" step="1" />
      </label>
      <button type="submit" disabled={busy}>
        {busy ? 'Planning your trip' : 'Plan my trip'}
      </button>
    </form>
  )
}

export default memo(TripForm)
