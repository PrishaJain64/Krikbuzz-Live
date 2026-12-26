import { request } from './client'

export const post = (path, body) => request(`/api/auth/${path}`, { body })
