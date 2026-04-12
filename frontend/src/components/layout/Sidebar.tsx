import { motion, AnimatePresence } from 'framer-motion';
import { PanelLeftClose, PanelLeftOpen } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { DataConnectivityHub } from '@/components/data/DataConnectivityHub';
import type { DataSource } from '@/lib/types';

interface SidebarProps {
  open: boolean;
  onToggle: () => void;
  dataSource: DataSource;
  onDataSourceChange: (ds: DataSource) => void;
}

export function Sidebar({ open, onToggle, dataSource, onDataSourceChange }: SidebarProps) {
  return (
    <>
      {/* Toggle Button (visible when closed) */}
      <AnimatePresence>
        {!open && (
          <motion.div
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -10 }}
            className="fixed left-3 top-16 z-40"
          >
            <Button
              variant="outline"
              size="icon"
              onClick={onToggle}
              className="w-8 h-8 rounded-lg shadow-soft hover:glow-violet transition-all bg-card/80 backdrop-blur-sm"
            >
              <PanelLeftOpen className="w-4 h-4" />
            </Button>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Sidebar Panel */}
      <AnimatePresence mode="wait">
        {open && (
          <motion.aside
            initial={{ width: 0, opacity: 0 }}
            animate={{ width: 300, opacity: 1 }}
            exit={{ width: 0, opacity: 0 }}
            transition={{ duration: 0.3, ease: [0.4, 0, 0.2, 1] }}
            className="absolute md:relative z-40 h-full border-r border-border/50 flex flex-col overflow-hidden bg-sidebar/95 backdrop-blur-md shadow-2xl md:shadow-none"
          >
            {/* Sidebar Header */}
            <div className="flex items-center justify-between p-4 pb-3">
              <h2 className="text-sm font-semibold text-foreground">Data Sources</h2>
              <Button
                variant="ghost"
                size="icon"
                onClick={onToggle}
                className="w-7 h-7 rounded-md hover:bg-muted/80"
              >
                <PanelLeftClose className="w-3.5 h-3.5" />
              </Button>
            </div>

            {/* Content */}
            <div className="flex-1 overflow-y-auto px-3 pb-4">
              <DataConnectivityHub
                dataSource={dataSource}
                onDataSourceChange={onDataSourceChange}
              />
            </div>

            {/* Sidebar Footer */}
            <div className="p-3 border-t border-border/50">
              <div className="flex items-center gap-2 text-[11px] text-muted-foreground">
                <div className="w-1.5 h-1.5 rounded-full bg-emerald-accent" />
                <span>System ready</span>
              </div>
            </div>
          </motion.aside>
        )}
      </AnimatePresence>
    </>
  );
}
