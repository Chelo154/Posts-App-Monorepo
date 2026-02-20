'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { Home, LogIn, UserPlus, LogOut, Feather } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Separator } from '@/components/ui/separator'
import { ThemeToggle } from '@/components/theme-toggle'
import { UserAvatar } from '@/components/user-avatar'
import { useAuth } from '@/lib/auth-context'
import { cn } from '@/lib/utils'

export function AppSidebar() {
  const { isAuthenticated, username, logout } = useAuth()
  const pathname = usePathname()

  return (
    <>
      {/* Desktop sidebar */}
      <aside className="hidden md:flex flex-col fixed left-0 top-0 bottom-0 w-64 border-r border-border bg-background p-4">
        <div className="flex flex-col gap-2 flex-1">
          {/* Logo */}
          <Link
            href="/"
            className="flex items-center gap-2 px-3 py-2 mb-2"
          >
            <Feather className="size-7 text-foreground" />
            <span className="text-xl font-bold text-foreground">Post</span>
          </Link>

          {/* Navigation */}
          <Link href="/" className="w-full">
            <Button
              variant={pathname === '/' ? 'secondary' : 'ghost'}
              className={cn(
                'w-full justify-start gap-3 text-base',
                pathname === '/' && 'font-semibold'
              )}
            >
              <Home className="size-5" />
              Home
            </Button>
          </Link>

          <Separator className="my-2" />

          {/* Auth section */}
          {isAuthenticated ? (
            <div className="flex flex-col gap-2">
              <div className="flex items-center gap-3 px-3 py-2">
                {username && <UserAvatar username={username} className="size-8" />}
                <div className="flex flex-col min-w-0">
                  <span className="text-sm font-semibold text-foreground truncate">
                    {username || 'User'}
                  </span>
                </div>
              </div>
              <Button
                variant="ghost"
                className="w-full justify-start gap-3 text-muted-foreground"
                onClick={logout}
              >
                <LogOut className="size-5" />
                Log out
              </Button>
            </div>
          ) : (
            <div className="flex flex-col gap-1">
              <Link href="/login" className="w-full">
                <Button
                  variant={pathname === '/login' ? 'secondary' : 'ghost'}
                  className="w-full justify-start gap-3"
                >
                  <LogIn className="size-5" />
                  Log in
                </Button>
              </Link>
              <Link href="/register" className="w-full">
                <Button
                  variant={pathname === '/register' ? 'secondary' : 'ghost'}
                  className="w-full justify-start gap-3"
                >
                  <UserPlus className="size-5" />
                  Register
                </Button>
              </Link>
            </div>
          )}
        </div>

        {/* Theme toggle at bottom */}
        <div className="flex items-center justify-between px-3 py-2">
          <span className="text-sm text-muted-foreground">Theme</span>
          <ThemeToggle />
        </div>
      </aside>

      {/* Mobile bottom bar */}
      <nav className="md:hidden fixed bottom-0 left-0 right-0 z-50 flex items-center justify-around border-t border-border bg-background/95 backdrop-blur-sm px-2 py-2 safe-bottom">
        <Link href="/">
          <Button
            variant={pathname === '/' ? 'secondary' : 'ghost'}
            size="icon"
            aria-label="Home"
          >
            <Home className="size-5" />
          </Button>
        </Link>

        {isAuthenticated ? (
          <>
            {username && (
              <Link href="/">
                <UserAvatar username={username} className="size-8" />
              </Link>
            )}
            <Button
              variant="ghost"
              size="icon"
              onClick={logout}
              aria-label="Log out"
            >
              <LogOut className="size-5" />
            </Button>
          </>
        ) : (
          <>
            <Link href="/login">
              <Button
                variant={pathname === '/login' ? 'secondary' : 'ghost'}
                size="icon"
                aria-label="Log in"
              >
                <LogIn className="size-5" />
              </Button>
            </Link>
            <Link href="/register">
              <Button
                variant={pathname === '/register' ? 'secondary' : 'ghost'}
                size="icon"
                aria-label="Register"
              >
                <UserPlus className="size-5" />
              </Button>
            </Link>
          </>
        )}

        <ThemeToggle />
      </nav>
    </>
  )
}
