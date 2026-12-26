import { useState } from 'react'

export function Field({ label, type = 'text', ...props }) {
  const [show, setShow] = useState(false)
  const secret = type === 'password'
  return (
    <label className="field">
      {label}
      <span>
        <input type={secret && show ? 'text' : type} required {...props} />
        {secret && (
          <button type="button" onClick={() => setShow(!show)}>{show ? 'Hide' : 'Show'}</button>
        )}
      </span>
    </label>
  )
}
