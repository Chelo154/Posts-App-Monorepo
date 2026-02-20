// --- API Request Types ---

export interface RegisterPayload {
  email: string
  password: string
  username: string
  name: string
  surname: string
  country: string
}

export interface LoginPayload {
  email: string
  password: string
}

export interface CreatePostPayload {
  content: string
}

// --- API Response Types ---

export interface Post {
  id: string
  content: string
  author: string
}

export interface PostDetail {
  id: string
  content: string
  author: string
  replies_to: string | null
  quotes: string | null
  replies: Post[]
  like_count: number
}

export interface PostsResponse {
  posts: Post[]
}

export interface AuthResponse {
  token: string
}

export interface MessageResponse {
  message: string
}

export interface ApiError {
  error: string
}
