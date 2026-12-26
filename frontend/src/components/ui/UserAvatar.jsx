import { Icon } from './art'

// Cloudinary resizes on the fly; the original avatars are over 1 MB each
export const thumb = (url) => url.replace('/upload/', '/upload/c_fill,w_200,h_200,q_auto,f_auto/')

export default function UserAvatar({ url }) {
  return url
    ? <img className="user-avatar" src={thumb(url)} alt="" />
    : <span className="user-avatar"><Icon name="user" /></span>
}
