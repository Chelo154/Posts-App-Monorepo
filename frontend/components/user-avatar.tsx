import { Avatar, AvatarFallback } from '@/components/ui/avatar'
import { cn } from '@/lib/utils'

const COLORS = [
  'bg-red-500',
  'bg-orange-500',
  'bg-amber-500',
  'bg-emerald-500',
  'bg-teal-500',
  'bg-cyan-500',
  'bg-blue-500',
  'bg-indigo-500',
  'bg-violet-500',
  'bg-pink-500',
]

function hashString(str: string): number {
  let hash = 0
  for (let i = 0; i < str.length; i++) {
    hash = str.charCodeAt(i) + ((hash << 5) - hash)
  }
  return Math.abs(hash)
}

interface UserAvatarProps {
  username: string
  className?: string
}

export function UserAvatar({ username, className }: UserAvatarProps) {
  const colorIndex = hashString(username) % COLORS.length
  const initial = username.charAt(0).toUpperCase()

  return (
    <Avatar className={cn('size-10', className)}>
      <AvatarFallback
        className={cn(
          COLORS[colorIndex],
          'text-white font-semibold text-sm'
        )}
      >
        {initial}
      </AvatarFallback>
    </Avatar>
  )
}
