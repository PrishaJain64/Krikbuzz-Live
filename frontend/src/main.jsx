import ReactDOM from 'react-dom/client'
import App from './app/App'
import './styles/styles.css'
import './styles/polish.css'
import './styles/layout.css'

ReactDOM.createRoot(document.getElementById('root')).render(<App />)

// Only in the built app: caching would get in the way of the dev server
if (import.meta.env.PROD && 'serviceWorker' in navigator) navigator.serviceWorker.register('/sw.js')
