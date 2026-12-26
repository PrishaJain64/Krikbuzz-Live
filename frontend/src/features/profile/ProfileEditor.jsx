import { useEffect, useState } from 'react'
import { useApp } from '../../context/AppContext'
import { getAvatars, updateMe, uploadAvatar } from '../../api'
import { Field } from '../../components/ui/Field'
import { thumb } from '../../components/ui/UserAvatar'

export default function ProfileEditor({ submitLabel, onDone }) {
  const { user, token, updateUser } = useApp()
  const [name, setName] = useState(user.name)
  const [avatar, setAvatar] = useState(user.avatar_id)
  const [avatars, setAvatars] = useState(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [photo, setPhoto] = useState(null) // { file, url } chosen but not yet saved

  useEffect(() => () => { if (photo) URL.revokeObjectURL(photo.url) }, [photo])
  const preview = photo?.url || (user.avatar_type === 'custom' && avatar === user.avatar_id && user.avatar_url)

  function choosePhoto(e) {
    const file = e.target.files[0]
    e.target.value = ''
    if (!file) return
    if (!['image/jpeg', 'image/png', 'image/webp'].includes(file.type)) return setError('Choose a JPEG, PNG or WebP image.')
    if (file.size > 5 * 1024 * 1024) return setError('The photo must be 5 MB or smaller.')
    setError(''); setPhoto({ file, url: URL.createObjectURL(file) })
  }

  useEffect(() => { getAvatars().then(setAvatars).catch((e) => { setAvatars([]); setError(e.message) }) }, [])

  async function save(e) {
    e.preventDefault()
    if (name.trim().length < 2) return setError('Enter a name with at least 2 characters.')
    setBusy(true); setError('')
    try {
      // Send the avatar only if it changed, so an uploaded photo is not replaced
      if (photo) { updateUser(await uploadAvatar(token, photo.file)); setPhoto(null) }
      updateUser(await updateMe(token, { name: name.trim(), ...(!photo && avatar !== user.avatar_id && { avatar_id: avatar }) }))
      onDone()
    } catch (err) {
      setError(err.message); setBusy(false)
    }
  }

  return (
    <form onSubmit={save}>
      <Field label="Display name" value={name} minLength={2} maxLength={100} onChange={(e) => setName(e.target.value)} />
      <b>Choose an avatar or upload your photo</b>
      {!avatars && <p className="muted">Loading avatars…</p>}
      <div className="avatar-grid">
        <label className={preview ? 'on' : undefined}>
          {preview ? <img src={preview} alt="Your photo. Choose another" /> : <span>＋ Upload photo</span>}
          <input type="file" accept="image/jpeg,image/png,image/webp" onChange={choosePhoto} />
        </label>
        {avatars?.map((a, i) => (
          <button key={a.id} type="button" aria-label={`Avatar ${i + 1}`} aria-pressed={!photo && avatar === a.id} onClick={() => { setPhoto(null); setAvatar(a.id) }}>
            <img src={thumb(a.url)} alt="" loading="lazy" />
          </button>
        ))}
      </div>
      {error && <p className="error" role="alert">{error}</p>}
      <button className="btn wide" disabled={busy}>{busy ? 'Saving…' : submitLabel}</button>
    </form>
  )
}
