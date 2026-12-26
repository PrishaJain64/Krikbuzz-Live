import React from 'react'
import ReactDOM from 'react-dom/client'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AppProvider } from './context'
import Landing from './pages/Landing'
import Login from './pages/Login'
import Signup from './pages/Signup'
import Matches from './pages/Matches'
import MatchCentre from './pages/MatchCentre'
import './styles.css'
import './polish.css'

ReactDOM.createRoot(document.getElementById('root')).render(
  <AppProvider>
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Landing />} />
        <Route path="/login" element={<Login />} />
        <Route path="/signup" element={<Signup />} />
        <Route path="/matches" element={<Matches />} />
        <Route path="/match/demo/:tab?" element={<MatchCentre />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  </AppProvider>,
)
