export async function createPlan(trip) {
  let response
  try {
    response = await fetch('/plan', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(trip),
    })
  } catch {
    throw new Error("Can't reach the planner. Check that the website and backend servers are running.")
  }

  if (response.ok) return response.json()
  if (response.status === 503) {
    throw new Error('Gemini is busy right now. Try again in a few minutes.')
  }
  if (response.status === 422) {
    throw new Error('Check the trip details and try again.')
  }
  throw new Error(
    "This trip couldn't be planned. Check that the backend is running and read its terminal, then try again.",
  )
}
