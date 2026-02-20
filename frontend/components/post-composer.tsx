'use client'

import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Textarea } from '@/components/ui/textarea'
import { UserAvatar } from '@/components/user-avatar'
import { useAuth } from '@/lib/auth-context'
import { createPost } from '@/lib/api'
import { toast } from 'sonner'

interface PostComposerProps {
  onPostCreated?: () => void
}

export function PostComposer({ onPostCreated }: PostComposerProps) {
  const { token, username, setUsername } = useAuth()
  const [content, setContent] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)

  async function handleSubmit() {
    if (!token || !content.trim()) return
    setIsSubmitting(true)
    try {
      const post = await createPost(content.trim(), token)
      // If we didn't have the username stored, learn it from the response
      if (!username && post.author) {
        setUsername(post.author)
      }
      setContent('')
      toast.success('Post created!')
      onPostCreated?.()
    } catch (err) {
      toast.error(err instanceof Error ? err.message : 'Failed to create post')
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
          placeholder="What's happening?"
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
            {isSubmitting ? 'Posting...' : 'Post'}
          </Button>
        </div>
      </div>
    </div>
  )
}
