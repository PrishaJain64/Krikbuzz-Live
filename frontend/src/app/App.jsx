import { BrowserRouter, Routes, Route, Navigate, useParams } from 'react-router-dom'
import { AppProvider } from '../context/AppContext'
import AppLayout from '../components/layout/AppLayout'
import RequireAuth from './RequireAuth'
import Landing from '../features/home/LandingPage'
import Login from '../features/auth/LoginPage'
import ForgotPassword from '../features/auth/ForgotPasswordPage'
import Signup from '../features/auth/SignupPage'
import Welcome from '../features/profile/WelcomePage'
import Profile from '../features/profile/ProfilePage'
import Matches from '../features/matches/MatchesPage'
import MatchCentre from '../features/match/MatchCentrePage'

// A new match id starts with fresh state
function Match() {
  const { id } = useParams()
  return <MatchCentre key={id} />
}

export default function App() {
  return (
    <AppProvider>
      <BrowserRouter>
        <Routes>
          <Route element={<AppLayout />}>
            <Route path="/" element={<Landing />} />
            <Route path="/login" element={<Login />} />
            <Route path="/forgot-password" element={<ForgotPassword />} />
            <Route path="/signup" element={<Signup />} />
            <Route element={<RequireAuth />}>
              <Route path="/welcome" element={<Welcome />} />
              <Route path="/profile" element={<Profile />} />
              <Route path="/matches" element={<Matches />} />
              <Route path="/match/:id/:tab?" element={<Match />} />
            </Route>
            <Route path="*" element={<Navigate to="/" replace />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </AppProvider>
  )
}
