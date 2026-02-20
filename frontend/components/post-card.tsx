'use client'

import { useState } from 'react'
import Link from 'next/link'
import { useRouter } from 'next/navigation'
import { MessageCircle, Repeat2, Trash2 } from 'lucide-react'
import { Button } from '@/components/ui/button'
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
import { UserAvatar } from '@/components/user-avatar'
import { useAuth } from '@/lib/auth-context'
import { deletePost } from '@/lib/api'
import type { Post } from '@/lib/types'
import { toast } from 'sonner'

interface PostCardProps {
  post: Post
  onDeleted?: () => void
  showActions?: boolean
}

export function PostCard({ post, onDeleted, showActions = true }: PostCardProps) {
  const { token, username } = useAuth()
  const router = useRouter()
  const [isDeleting, setIsDeleting] = useState(false)
  const isOwner = username === post.author

  async function handleDelete() {
    if (!token) return
    setIsDeleting(true)
    try {
      await deletePost(post.id, token)
      toast.success('Post deleted')
      onDeleted?.()
    } catch (err) {
      toast.error(err instanceof Error ? err.message : 'Failed to delete post')
    } finally {
      setIsDeleting(false)
    }
  }

  return (
    <article className="flex gap-3 px-4 py-3 border-b border-border transition-colors hover:bg-muted/50">
      <Link href={`/post/${post.id}`} className="shrink-0">
        <UserAvatar username={post.author} />
      </Link>

      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2">
          <Link
            href={`/post/${post.id}`}
            className="font-semibold text-sm text-foreground hover:underline truncate"
          >
            @{post.author}
          </Link>
        </div>

        <Link href={`/post/${post.id}`} className="block">
          <p className="text-foreground text-sm mt-1 whitespace-pre-wrap break-words">
            {post.content}
          </p>
        </Link>

        {showActions && (
          <div className="flex items-center gap-1 mt-2 -ml-2">
            <Button
              variant="ghost"
              size="sm"
              className="text-muted-foreground hover:text-foreground gap-1.5 h-8 px-2"
              onClick={(e) => {
                e.preventDefault()
                router.push(`/post/${post.id}`)
              }}
              aria-label="Reply"
            >
              <MessageCircle className="size-4" />
              <span className="text-xs">Reply</span>
            </Button>

            <Button
              variant="ghost"
              size="sm"
              className="text-muted-foreground hover:text-foreground gap-1.5 h-8 px-2"
              onClick={(e) => {
                e.preventDefault()
                router.push(`/post/${post.id}?action=quote`)
              }}
              aria-label="Quote"
            >
              <Repeat2 className="size-4" />
              <span className="text-xs">Quote</span>
            </Button>

            {isOwner && (
              <AlertDialog>
                <AlertDialogTrigger asChild>
                  <Button
                    variant="ghost"
                    size="sm"
                    className="text-muted-foreground hover:text-destructive gap-1.5 h-8 px-2"
                    aria-label="Delete post"
                  >
                    <Trash2 className="size-4" />
                    <span className="text-xs">Delete</span>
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
        )}
      </div>
    </article>
  )
}
