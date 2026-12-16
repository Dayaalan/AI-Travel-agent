import { memo } from 'react'
import { count, mapsLink, money } from '../format.js'
import Photo from './Photo.jsx'

const CATEGORIES = {
  travel: 'Travel',
  stay: 'Stay',
  food: 'Food',
  activities: 'Activities',
  other: 'Other',
}

function Budget({ plan }) {
  const scale = Math.max(plan.total, plan.budget)
  const used = Object.entries(CATEGORIES).filter(([key]) => plan.category_totals[key] > 0)

  return (
    <section className="budget" aria-labelledby="budget-title">
      <div className="budget-head">
        <div>
          <h3 id="budget-title">Estimated cost</h3>
          <p className="total">{money(plan.total)}</p>
          <p className="muted">Your budget is {money(plan.budget)}</p>
        </div>
        <p className={plan.within_budget ? 'verdict ok' : 'verdict over'}>
          {plan.within_budget
            ? `${money(plan.remaining)} left`
            : `${money(-plan.remaining)} over budget`}
        </p>
      </div>

      <div className="meter" aria-hidden="true">
        {used.map(([key]) => (
          <span
            key={key}
            className={`fill ${key}`}
            style={{ width: `${(plan.category_totals[key] / scale) * 100}%` }}
          />
        ))}
        {!plan.within_budget && (
          <span className="limit" style={{ left: `${(plan.budget / scale) * 100}%` }} />
        )}
      </div>

      <ul className="legend">
        {used.map(([key, label]) => (
          <li key={key}>
            <span className={`dot ${key}`} />
            {label} <strong>{money(plan.category_totals[key])}</strong>
          </li>
        ))}
      </ul>

      {!plan.within_budget && <p className="advice">{plan.message}</p>}
    </section>
  )
}

function PlanView({ trip, plan }) {
  const { destination } = trip
  const places = plan.top_places ?? []
  const stays = plan.stays ?? []

  return (
    <article className="plan">
      <header className="arrival">
        <Photo query={`${destination} tourism`} name={destination} size={960} eager />
        <div className="sign">
          <h2>{destination}</h2>
          <p>
            From {trip.start} for {count(trip.days, 'day')}, {count(trip.travellers, 'traveller')}
          </p>
        </div>
      </header>

      <Budget plan={plan} />

      {places.length > 0 && (
        <section>
          <h3>Places to see</h3>
          <ul className="places">
            {places.map((place) => (
              <li key={place.name}>
                <Photo
                  query={`${place.name} ${destination}`}
                  name={place.name}
                  town={destination}
                />
                <h4>{place.name}</h4>
                <p>{place.description}</p>
                <a href={mapsLink(place.name, destination)} target="_blank" rel="noreferrer">
                  Open in Google Maps
                </a>
              </li>
            ))}
          </ul>
        </section>
      )}

      {stays.length > 0 && (
        <section>
          <h3>Where to stay</h3>
          <ul className="stays">
            {stays.map((stay) => (
              <li key={`${stay.name}-${stay.area}`}>
                <Photo
                  query={`${stay.area} ${destination}`}
                  name={stay.area}
                  town={destination}
                  caption={`Area photo: ${stay.area}`}
                />
                <div>
                  <h4>{stay.name}</h4>
                  <p className="muted">{stay.area}</p>
                  <p>{stay.description}</p>
                  <p className="price">
                    <strong>{money(stay.price_per_night)}</strong> per night, estimated
                  </p>
                  <a
                    href={mapsLink(stay.name, stay.area, destination)}
                    target="_blank"
                    rel="noreferrer"
                  >
                    See photos of this stay on Google Maps
                  </a>
                </div>
              </li>
            ))}
          </ul>
        </section>
      )}

      <section>
        <h3>Day by day</h3>
        <ol className="days">
          {plan.days.map((day) => (
            <li key={day.day}>
              <div className="day-head">
                <h4>
                  <span>Day {day.day}</span> {day.title}
                </h4>
                <strong>{money(day.total)}</strong>
              </div>
              <ul>
                {day.items.map((item, index) => (
                  <li key={index}>
                    <span className={`dot ${item.category}`} title={CATEGORIES[item.category]} />
                    <span>{item.description}</span>
                    <span className="cost">{money(item.cost)}</span>
                  </li>
                ))}
              </ul>
            </li>
          ))}
        </ol>
      </section>

      {plan.notes && (
        <section className="notes">
          <h3>Good to know</h3>
          <p>{plan.notes}</p>
        </section>
      )}
    </article>
  )
}

export default memo(PlanView)
