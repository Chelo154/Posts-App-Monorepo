'use client'

import { useState, useEffect, useCallback } from 'react'
import { useParams, useSearchParams, useRouter } from 'next/navigation'
import Link from 'next/link'
import {
  ArrowLeft,
  MessageCircle,
  Repeat2,
  Trash2,
  Heart,
} from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Separator } from '@/components/ui/separator'
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from '@/components/ui/alert-dialog'
import { Skeleton } from '@/components/ui/skeleton'
import { UserAvatar } from '@/components/user-avatar'
import { PostCard } from '@/components/post-card'
import { ReplyComposer } from '@/components/reply-composer'
import { QuoteEmbed } from '@/components/quote-embed'
import { useAuth } from '@/lib/auth-context'
import { getPost, deletePost } from '@/lib/api'
import type { PostDetail } from '@/lib/types'
import { toast } from 'sonner'

export default function PostDetailPage() {
  const params = useParams()
  const searchParams = useSearchParams()
  const router = useRouter()
  const { token, username, isAuthenticated } = useAuth()

  const postId = params.id as string
  const showQuoteComposer = searchParams.get('action') === 'quote'

  const [post, setPost] = useState<PostDetail | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [isDeleting, setIsDeleting] = useState(false)
  const [composerMode, setComposerMode] = useState<'reply' | 'quote'>(
    showQuoteComposer ? 'quote' : 'reply'
  )

  const fetchPost = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await getPost(postId)
      setPost(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load post')
    } finally {
      setLoading(false)
    }
  }, [postId])

  useEffect(() => {
    fetchPost()
  }, [fetchPost])

  async function handleDelete() {
    if (!token || !post) return
    setIsDeleting(true)
    try {
      await deletePost(post.id, token)
      toast.success('Post deleted')
      router.push('/')
    } catch (err) {
      toast.error(err instanceof Error ? err.message : 'Failed to delete post')
    } finally {
      setIsDeleting(false)
    }
  }

  const isOwner = post && username === post.author

  if (loading) {
    return (
      <div className="mx-auto max-w-xl min-h-screen border-x border-border">
        <header className="sticky top-0 z-40 flex items-center gap-4 border-b border-border bg-background/95 backdrop-blur-sm px-4 py-3">
          <Button variant="ghost" size="icon-sm" onClick={() => router.back()} aria-label="Go back">
            <ArrowLeft className="size-5" />
          </Button>
          <h1 className="text-lg font-bold text-foreground">Post</h1>
        </header>
        <div className="p-4 flex flex-col gap-3">
          <div className="flex items-center gap-3">
            <Skeleton className="size-10 rounded-full" />
            <Skeleton className="h-4 w-24" />
          </div>
          <Skeleton className="h-5 w-full" />
          <Skeleton className="h-5 w-3/4" />
        </div>
      </div>
    )
  }

  if (error || !post) {
    return (
      <div className="mx-auto max-w-xl min-h-screen border-x border-border">
        <header className="sticky top-0 z-40 flex items-center gap-4 border-b border-border bg-background/95 backdrop-blur-sm px-4 py-3">
          <Button variant="ghost" size="icon-sm" onClick={() => router.back()} aria-label="Go back">
            <ArrowLeft className="size-5" />
          </Button>
          <h1 className="text-lg font-bold text-foreground">Post</h1>
        </header>
        <div className="flex flex-col items-center justify-center py-16 px-4 text-center">
          <p className="text-lg font-semibold text-foreground mb-1">Post not found</p>
          <p className="text-sm text-muted-foreground">{error || 'This post may have been deleted.'}</p>
          <Button variant="outline" className="mt-4 rounded-full" onClick={() => router.push('/')}>
            Back to Home
          </Button>
        </div>
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-xl min-h-screen border-x border-border">
      {/* Header */}
      <header className="sticky top-0 z-40 flex items-center gap-4 border-b border-border bg-background/95 backdrop-blur-sm px-4 py-3">
        <Button variant="ghost" size="icon-sm" onClick={() => router.back()} aria-label="Go back">
          <ArrowLeft className="size-5" />
        </Button>
        <h1 className="text-lg font-bold text-foreground">Post</h1>
      </header>

      {/* Reply-to context */}
      {post.replies_to && (
        <div className="px-4 py-2 border-b border-border">
          <Link
            href={`/post/${post.replies_to}`}
            className="text-sm text-muted-foreground hover:text-foreground hover:underline"
          >
            Replying to a post
          </Link>
        </div>
      )}

      {/* Post content */}
      <div className="px-4 py-4">
        <div className="flex items-center gap-3">
          <UserAvatar username={post.author} />
          <span className="font-bold text-foreground">@{post.author}</span>
        </div>

        <p className="text-foreground text-base mt-3 whitespace-pre-wrap break-words leading-relaxed">
          {post.content}
        </p>

        {/* Quoted post embed */}
        {post.quotes && <QuoteEmbed postId={post.quotes} />}

        {/* Stats */}
        <div className="flex items-center gap-4 mt-4 py-2 border-t border-border text-sm text-muted-foreground">
          <div className="flex items-center gap-1.5">
            <Heart className="size-4" />
            <span>{post.like_count}</span>
          </div>
          <div className="flex items-center gap-1.5">
            <MessageCircle className="size-4" />
            <span>{post.replies.length}</span>
          </div>
        </div>

        {/* Action buttons */}
        <div className="flex items-center gap-2 py-2 border-t border-border">
          {isAuthenticated && (
            <>
              <Button
                variant={composerMode === 'reply' ? 'secondary' : 'ghost'}
                size="sm"
                className="gap-1.5 rounded-full"
                onClick={() => setComposerMode('reply')}
              >
                <MessageCircle className="size-4" />
                Reply
              </Button>
              <Button
                variant={composerMode === 'quote' ? 'secondary' : 'ghost'}
                size="sm"
                className="gap-1.5 rounded-full"
                onClick={() => setComposerMode('quote')}
              >
                <Repeat2 className="size-4" />
                Quote
              </Button>
            </>
          )}

          {isOwner && (
            <AlertDialog>
              <AlertDialogTrigger asChild>
                <Button
                  variant="ghost"
                  size="sm"
                  className="gap-1.5 rounded-full text-muted-foreground hover:text-destructive ml-auto"
                >
                  <Trash2 className="size-4" />
                  Delete
                </Button>
              </AlertDialogTrigger>
              <AlertDialogContent>
                <AlertDialogHeader>
                  <AlertDialogTitle>Delete post?</AlertDialogTitle>
                  <AlertDialogDescription>
                    This action cannot be undone. This will permanently delete your post.
                  </AlertDialogDescription>
                </AlertDialogHeader>
                <AlertDialogFooter>
                  <AlertDialogCancel>Cancel</AlertDialogCancel>
                  <AlertDialogAction
                    onClick={handleDelete}
                    disabled={isDeleting}
                    className="bg-destructive text-white hover:bg-destructive/90"
                  >
                    {isDeleting ? 'Deleting...' : 'Delete'}
                  </AlertDialogAction>
                </AlertDialogFooter>
              </AlertDialogContent>
            </AlertDialog>
          )}
        </div>
      </div>

      <Separator />

      {/* Composer */}
      {isAuthenticated && (
        <ReplyComposer
          postId={post.id}
          mode={composerMode}
          onSubmitted={fetchPost}
        />
      )}

      {/* Replies */}
      {post.replies.length > 0 && (
        <div>
          <div className="px-4 py-2 border-b border-border">
            <h2 className="text-sm font-semibold text-foreground">
              Replies ({post.replies.length})
            </h2>
          </div>
          {post.replies.map((reply) => (
            <PostCard
              key={reply.id}
              post={reply}
              onDeleted={fetchPost}
            />
          ))}
        </div>
      )}
    </div>
  )
}
