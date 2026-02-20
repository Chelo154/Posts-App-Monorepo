'use client'

import { useState, useEffect, useCallback } from 'react'
import { Feather } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { PostCard } from '@/components/post-card'
import { PostComposer } from '@/components/post-composer'
import { FeedSkeleton } from '@/components/feed-skeleton'
import { useAuth } from '@/lib/auth-context'
import { getPosts } from '@/lib/api'
import type { Post } from '@/lib/types'

const PAGE_SIZE = 20

export default function HomePage() {
  const { isAuthenticated } = useAuth()
  const [posts, setPosts] = useState<Post[]>([])
  const [limit, setLimit] = useState(PAGE_SIZE)
  const [loading, setLoading] = useState(true)
  const [loadingMore, setLoadingMore] = useState(false)
  const [hasMore, setHasMore] = useState(true)

  const fetchPosts = useCallback(async (currentLimit: number, isLoadMore = false) => {
    if (isLoadMore) {
      setLoadingMore(true)
    } else {
      setLoading(true)
    }
    try {
      const data = await getPosts(currentLimit)
      setPosts(data)
      // If we got fewer posts than requested, there are no more
      setHasMore(data.length >= currentLimit)
    } catch {
      // silently handle - posts may not be available yet
    } finally {
      setLoading(false)
      setLoadingMore(false)
    }
  }, [])

  useEffect(() => {
    fetchPosts(limit)
  }, [fetchPosts, limit])

  function handleLoadMore() {
    const newLimit = limit + PAGE_SIZE
    setLimit(newLimit)
    fetchPosts(newLimit, true)
  }

  function handleRefresh() {
    fetchPosts(limit)
  }

  return (
    <div className="mx-auto max-w-xl min-h-screen border-x border-border">
      {/* Header */}
      <header className="sticky top-0 z-40 flex items-center gap-2 border-b border-border bg-background/95 backdrop-blur-sm px-4 py-3">
        <Feather className="size-5 text-foreground md:hidden" />
        <h1 className="text-lg font-bold text-foreground">Home</h1>
      </header>

      {/* Composer */}
      {isAuthenticated && <PostComposer onPostCreated={handleRefresh} />}

      {/* Feed */}
      {loading ? (
        <FeedSkeleton />
      ) : posts.length === 0 ? (
        <div className="flex flex-col items-center justify-center py-16 px-4 text-center">
          <Feather className="size-12 text-muted-foreground mb-4" />
          <h2 className="text-lg font-semibold text-foreground mb-1">No posts yet</h2>
          <p className="text-sm text-muted-foreground">
            {isAuthenticated
              ? 'Be the first to share something!'
              : 'Log in to start posting.'}
          </p>
        </div>
      ) : (
        <>
          {posts.map((post) => (
            <PostCard
              key={post.id}
              post={post}
              onDeleted={handleRefresh}
            />
          ))}

          {/* Load more */}
          {hasMore && (
            <div className="flex justify-center py-4">
              <Button
                variant="outline"
                onClick={handleLoadMore}
                disabled={loadingMore}
                className="rounded-full"
              >
                {loadingMore ? 'Loading...' : 'Load more'}
              </Button>
            </div>
          )}
        </>
      )}
    </div>
  )
}
