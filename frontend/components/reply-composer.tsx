'use client'

import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Textarea } from '@/components/ui/textarea'
import { UserAvatar } from '@/components/user-avatar'
import { useAuth } from '@/lib/auth-context'
import { replyToPost, quotePost } from '@/lib/api'
import { toast } from 'sonner'

interface ReplyComposerProps {
  postId: string
  mode: 'reply' | 'quote'
  onSubmitted?: () => void
}

export function ReplyComposer({ postId, mode, onSubmitted }: ReplyComposerProps) {
  const { token, username, setUsername } = useAuth()
  const [content, setContent] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)

  const label = mode === 'reply' ? 'Reply' : 'Quote'
  const placeholder =
    mode === 'reply' ? 'Post your reply...' : 'Add a comment to this post...'

  async function handleSubmit() {
    if (!token || !content.trim()) return
    setIsSubmitting(true)
    try {
      const fn = mode === 'reply' ? replyToPost : quotePost
      const post = await fn(postId, content.trim(), token)
      if (!username && post.author) {
        setUsername(post.author)
      }
      setContent('')
      toast.success(`${label} posted!`)
      onSubmitted?.()
    } catch (err) {
      toast.error(
        err instanceof Error ? err.message : `Failed to ${mode}`
      )
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <div className="flex gap-3 px-4 py-3 border-b border-border">
      {username && (
        <div className="shrink-0 pt-1">
          <UserAvatar username={username} />
        </div>
      )}
      <div className="flex-1 flex flex-col gap-3">
        <Textarea
          placeholder={placeholder}
          value={content}
          onChange={(e) => setContent(e.target.value)}
          className="resize-none border-0 bg-transparent shadow-none focus-visible:ring-0 focus-visible:border-0 p-0 text-base min-h-[60px] placeholder:text-muted-foreground"
          rows={2}
        />
        <div className="flex justify-end">
          <Button
            onClick={handleSubmit}
            disabled={!content.trim() || isSubmitting}
            size="sm"
            className="rounded-full px-5"
          >
            {isSubmitting ? `${label}ing...` : label}
          </Button>
        </div>
      </div>
    </div>
  )
}
