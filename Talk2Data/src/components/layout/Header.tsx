import { motion } from 'framer-motion';
import { Moon, Sun, Database, Sparkles, MessageSquarePlus } from 'lucide-react';
import { Button } from '@/components/ui/button';
import type { Theme } from '@/lib/types';

interface HeaderProps {
  theme: Theme;
  onToggleTheme: () => void;
  onNewChat: () => void;
  sidebarOpen: boolean;
  rightPanelOpen: boolean;
  onToggleSidebar: () => void;
  onToggleRightPanel: () => void;
}

export function Header({ theme, onToggleTheme, onNewChat }: HeaderProps) {
  return (
    <motion.header
      initial={{ y: -20, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ duration: 0.4, ease: 'easeOut' }}
      className="h-14 border-b border-border/50 flex items-center justify-between px-5 glass-strong z-50 relative"
    >
      {/* Brand */}
      <div className="flex items-center gap-3">
        <div className="relative">
          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-[oklch(0.55_0.22_280)] to-[oklch(0.70_0.18_200)] flex items-center justify-center shadow-lg">
            <Sparkles className="w-4 h-4 text-white" />
          </div>
          <div className="absolute -top-0.5 -right-0.5 w-2.5 h-2.5 rounded-full bg-[oklch(0.70_0.17_155)] border-2 border-background animate-subtle-pulse" />
        </div>
        <div className="flex flex-col">
          <h1 className="text-sm font-semibold tracking-tight leading-none">
            Seamless <span className="text-gradient">Talk-to-Data</span>
          </h1>
          <span className="text-[10px] text-muted-foreground font-medium tracking-wide uppercase">
            Multi-Agent AI Analytics
          </span>
        </div>
      </div>

      {/* Center Status */}
      <div className="hidden md:flex items-center gap-2">
        <div className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-muted/50 border border-border/50">
          <Database className="w-3 h-3 text-muted-foreground" />
          <span className="text-xs text-muted-foreground">No source connected</span>
          <span className="w-1.5 h-1.5 rounded-full bg-amber-accent animate-subtle-pulse" />
        </div>
      </div>

      {/* Actions */}
      <div className="flex items-center gap-2">
        <Button
          variant="ghost"
          size="sm"
          onClick={onNewChat}
          className="h-8 gap-1.5 rounded-lg text-xs hover:bg-muted/80 transition-colors text-muted-foreground hover:text-foreground"
        >
          <MessageSquarePlus className="w-4 h-4" />
          <span className="hidden sm:inline">New Chat</span>
        </Button>
        <div className="w-px h-5 bg-border/50" />
        <Button
          variant="ghost"
          size="icon"
          onClick={onToggleTheme}
          className="w-8 h-8 rounded-lg hover:bg-muted/80 transition-colors"
        >
          <motion.div
            initial={false}
            animate={{ rotate: theme === 'dark' ? 180 : 0 }}
            transition={{ duration: 0.3 }}
          >
            {theme === 'dark' ? (
              <Sun className="w-4 h-4 text-amber-accent" />
            ) : (
              <Moon className="w-4 h-4 text-muted-foreground" />
            )}
          </motion.div>
        </Button>
      </div>
    </motion.header>
  );
}
