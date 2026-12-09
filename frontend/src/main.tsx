import { Analytics } from '@vercel/analytics/react'
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'

import { App } from './App'
import './index.css'
import { startTelemetry } from './telemetry'

// NaIA phase 0 gate check: first commit.
// NaIA phase 0 gate check: second commit, pushed after the approval.
startTelemetry()

const root = document.getElementById('root')
if (!root) throw new Error('Missing #root element')

createRoot(root).render(
  <StrictMode>
    <App />
    {/* Vercel Web Analytics: no cookies; it only counts on Vercel and does nothing locally. */}
    <Analytics />
  </StrictMode>,
)
