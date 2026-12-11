import { useEffect, useState } from 'react'

import { api, type Message } from './api/client'
import { formatDate } from './lib/format'
import { text } from './text'

type State = { status: 'loading' } | { status: 'error' } | { status: 'ready'; messages: Message[] }

export function App() {
  const [state, setState] = useState<State>({ status: 'loading' })

  useEffect(() => {
    let active = true
    api
      .GET('/api/messages')
      .then(({ data }) => {
        if (active) setState(data ? { status: 'ready', messages: data } : { status: 'error' })
      })
      .catch(() => {
        if (active) setState({ status: 'error' })
      })
    return () => {
      active = false
    }
  }, [])

  return (
    <>
      <main>
        <h1>{document.title}</h1>
        {state.status === 'loading' && <p>{text.loading}</p>}
        {state.status === 'error' && <p role="alert">{text.unavailable}</p>}
        {state.status === 'ready' && (
          <ul aria-label="Messages">
            {state.messages.map((message) => (
              <li key={message.id}>
                {message.text}{' '}
                <time dateTime={message.created_at}>{formatDate(message.created_at)}</time>
              </li>
            ))}
          </ul>
        )}
      </main>
      <footer>{text.footer}</footer>
    </>
  )
}
