import { useApp } from '../../context/AppContext'

export function ThemeToggle() {
  const { theme, toggleTheme } = useApp()
  return (
    <button type="button" className="round" onClick={toggleTheme}
      aria-label={theme === 'dark' ? 'Use light theme' : 'Use dark theme'}>{theme === 'dark' ? '☀' : '☾'}</button>
  )
}
