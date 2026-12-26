import { Navigate, Outlet } from 'react-router-dom'
import { useApp } from '../context/AppContext'

export default function RequireAuth() {
  return useApp().user ? <Outlet /> : <Navigate to="/login" replace />
}
