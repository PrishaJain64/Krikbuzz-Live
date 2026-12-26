// Small inline drawings: avatars, flags and icons
const skins = ['#f7b58b', '#d99066', '#ffcba4', '#b8764f']
const shirts = ['#2f6fb3', '#10b77f', '#2a9d8f', '#e0574f', '#8b5cf6', '#e9a23b']
const backs = ['#dbeafe', '#d1fae5', '#ffe4cc', '#fee2e2', '#ede9fe', '#fef3c7']

export function Avatar({ id = 0 }) {
  const n = Number(id) || 0
  return (
    <svg className="avatar" viewBox="0 0 40 40" aria-hidden="true">
      <circle cx="20" cy="20" r="20" fill={backs[n % backs.length]} />
      <path d="M7 35c1-9 7-12 13-12s12 3 13 12a20 20 0 0 1-26 0z" fill={shirts[n % shirts.length]} />
      <rect x="17" y="20" width="6" height="6" rx="3" fill={skins[n % skins.length]} />
      <circle cx="20" cy="16" r="8" fill={skins[n % skins.length]} />
      <path d="M11.5 16C10 8 16 5 21 6c6 0 9 4 7.500 11-2-5-4-6-6-6-3 2-8 2-11 5z" fill="#27303f" />
    </svg>
  )
}

export function Flag({ team }) {
  return team === 'India' ? (
    <svg className="flag" viewBox="0 0 30 20" role="img" aria-label="India">
      <path fill="#f93" d="M0 0h30v7H0z" /><path fill="#fff" d="M0 7h30v6H0z" /><path fill="#138808" d="M0 13h30v7H0z" />
      <circle cx="15" cy="10" r="2.6" fill="none" stroke="#000080" strokeWidth=".8" />
    </svg>
  ) : (
    <svg className="flag" viewBox="0 0 30 20" role="img" aria-label="Australia">
      <path fill="#012169" d="M0 0h30v20H0z" />
      <path stroke="#fff" strokeWidth="2.400" d="M0 0l15 10M15 0L0 10M7.500 0v10M0 5h15" />
      <path stroke="#e4002b" strokeWidth="1.200" d="M7.500 0v10M0 5h15" />
      {[[7.5, 15, 1.8], [22, 4, 1], [19, 9, 1], [26, 8, 1], [22, 16, 1.2]].map(([x, y, r]) => (
        <circle key={`${x}-${y}`} cx={x} cy={y} r={r} fill="#fff" />
      ))}
    </svg>
  )
}

const paths = {
  user: 'M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4 21a8 8 0 0 1 16 0',
  home: 'M3 11l9-8 9 8M5 10v10h14V10',
  calendar: 'M4 5h16v16H4zM4 10h16M8 3v4M16 3v4',
  bell: 'M6 16V10a6 6 0 0 1 12 0v6l2 2H4zM10 21h4',
  users: 'M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM2 21v-2a4 4 0 0 1 4-4h6a4 4 0 0 1 4 4v2M16 3.500a4 4 0 0 1 0 7M22 21v-2a4 4 0 0 0-3-3.800',
  trophy: 'M7 4h10v5a5 5 0 0 1-10 0V4zM7 6H4v2a3 3 0 0 0 3 3M17 6h3v2a3 3 0 0 1-3 3M12 14v4M8 21h8M9 18h6',
}
export const Icon = ({ name }) => (
  <svg className="glyph" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.800"
    strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={paths[name]} /></svg>
)
