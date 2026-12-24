// Sends API calls to the configured backend and adds the access key.
const LOCAL = 'http://127.0.0.1:8000'
const BASE = import.meta.env.VITE_API_URL || LOCAL
const realFetch = window.fetch.bind(window)
let asking = false

window.fetch = async (input, options = {}) => {
  if (typeof input !== 'string' || !input.startsWith(LOCAL)) {
    return realFetch(input, options)
  }

  const headers = new Headers(options.headers)
  const key = sessionStorage.getItem('mailpilot-key')
  if (key) headers.set('X-API-Key', key)

  const response = await realFetch(BASE + input.slice(LOCAL.length), { ...options, headers })

  if (response.status === 401 && !asking) {
    asking = true
    const entered = window.prompt('MailPilot access key')
    if (entered) {
      sessionStorage.setItem('mailpilot-key', entered)
      window.location.reload()
    }
  }
  return response
}
