import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Route, Routes } from 'react-router-dom'

import Layout from './components/Layout.jsx'
import Dashboard from './pages/Dashboard/index.jsx'
import JobDetail from './pages/JobDetail/index.jsx'
import JobsList from './pages/JobsList/index.jsx'
import NewRun from './pages/NewRun/index.jsx'
import Settings from './pages/Settings/index.jsx'

import './index.css'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route path="/" element={<Dashboard />} />
          <Route path="/new" element={<NewRun />} />
          <Route path="/jobs" element={<JobsList />} />
          <Route path="/jobs/:id" element={<JobDetail />} />
          <Route path="/settings" element={<Settings />} />
        </Route>
      </Routes>
    </BrowserRouter>
  </StrictMode>,
)
