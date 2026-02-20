import type {
  RegisterPayload,
  LoginPayload,
  Post,
  PostDetail,
  PostsResponse,
  AuthResponse,
  MessageResponse,
} from './types'

function getBaseUrl(): string {
  return process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
}

async function request<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const url = `${getBaseUrl()}${path}`
  const res = await fetch(url, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
  })

  const data = await res.json()

  if (!res.ok) {
    throw new Error(data.error || `Request failed with status ${res.status}`)
  }

  return data as T
}

function authHeaders(token: string): Record<string, string> {
  return { Authorization: `Bearer ${token}` }
}

// --- Auth ---

export async function register(payload: RegisterPayload): Promise<MessageResponse> {
  return request<MessageResponse>('/auth/register', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export async function login(payload: LoginPayload): Promise<AuthResponse> {
  return request<AuthResponse>('/auth/login', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

// --- Posts ---

export async function getPosts(limit: number = 20): Promise<Post[]> {
  const data = await request<PostsResponse>(`/posts?limit=${limit}`)
  return data.posts
}

export async function getPost(id: string): Promise<PostDetail> {
  return request<PostDetail>(`/posts/${id}`)
}

export async function createPost(content: string, token: string): Promise<Post> {
  return request<Post>('/posts', {
    method: 'POST',
    body: JSON.stringify({ content }),
    headers: authHeaders(token),
  })
}

export async function deletePost(id: string, token: string): Promise<MessageResponse> {
  return request<MessageResponse>(`/posts/${id}`, {
    method: 'DELETE',
    headers: authHeaders(token),
  })
}

export async function replyToPost(
  postId: string,
  content: string,
  token: string
): Promise<Post> {
  return request<Post>(`/posts/${postId}/reply`, {
    method: 'POST',
    body: JSON.stringify({ content }),
    headers: authHeaders(token),
  })
}

export async function quotePost(
  postId: string,
  content: string,
  token: string
): Promise<Post> {
  return request<Post>(`/posts/${postId}/quote`, {
    method: 'POST',
    body: JSON.stringify({ content }),
    headers: authHeaders(token),
  })
}
