'use client'

import { useState, useEffect } from 'react'
import Link from 'next/link'
import { UserAvatar } from '@/components/user-avatar'
import { Skeleton } from '@/components/ui/skeleton'
import { getPost } from '@/lib/api'
import type { PostDetail } from '@/lib/types'

interface QuoteEmbedProps {
  postId: string
}

export function QuoteEmbed({ postId }: QuoteEmbedProps) {
  const [quotedPost, setQuotedPost] = useState<PostDetail | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(false)

  useEffect(() => {
    async function fetchQuote() {
      try {
        const data = await getPost(postId)
        setQuotedPost(data)
      } catch {
        setError(true)
      } finally {
        setLoading(false)
      }
    }
    fetchQuote()
  }, [postId])

  if (loading) {
    return (
      <div className="rounded-lg border border-border p-3 mt-2">
        <div className="flex items-center gap-2">
          <Skeleton className="size-5 rounded-full" />
          <Skeleton className="h-3 w-20" />
        </div>
        <Skeleton className="h-3 w-full mt-2" />
      </div>
    )
  }

  if (error || !quotedPost) {
    return (
      <div className="rounded-lg border border-border p-3 mt-2 text-sm text-muted-foreground">
        Quoted post is unavailable
      </div>
    )
  }

  return (
    <Link href={`/post/${quotedPost.id}`} className="block mt-2">
      <div className="rounded-lg border border-border p-3 transition-colors hover:bg-muted/50">
        <div className="flex items-center gap-2">
          <UserAvatar username={quotedPost.author} className="size-5" />
          <span className="text-sm font-semibold text-foreground">
            @{quotedPost.author}
          </span>
        </div>
        <p className="text-sm text-foreground mt-1 line-clamp-3 whitespace-pre-wrap break-words">
          {quotedPost.content}
        </p>
      </div>
    </Link>
  )
}
