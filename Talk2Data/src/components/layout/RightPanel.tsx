import { motion, AnimatePresence } from 'framer-motion';
import { PanelRightClose, PanelRightOpen } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { MetricBuilder } from '@/components/metrics/MetricBuilder';
import type { DerivedMetric } from '@/lib/types';

interface RightPanelProps {
  open: boolean;
  onToggle: () => void;
  metrics: DerivedMetric[];
  onMetricsChange: (metrics: DerivedMetric[]) => void;
  availableColumns: string[];
}

export function RightPanel({ open, onToggle, metrics, onMetricsChange, availableColumns }: RightPanelProps) {
  return (
    <>
      {/* Toggle Button (visible when closed) */}
      <AnimatePresence>
        {!open && (
          <motion.div
            initial={{ opacity: 0, x: 10 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: 10 }}
            className="fixed right-3 top-16 z-40"
          >
            <Button
              variant="outline"
              size="icon"
              onClick={onToggle}
              className="w-8 h-8 rounded-lg shadow-soft hover:glow-violet transition-all bg-card/80 backdrop-blur-sm"
            >
              <PanelRightOpen className="w-4 h-4" />
            </Button>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Right Panel */}
      <AnimatePresence mode="wait">
        {open && (
          <motion.aside
            initial={{ width: 0, opacity: 0 }}
            animate={{ width: 340, opacity: 1 }}
            exit={{ width: 0, opacity: 0 }}
            transition={{ duration: 0.3, ease: [0.4, 0, 0.2, 1] }}
            className="absolute right-0 md:relative z-40 h-full border-l border-border/50 flex flex-col overflow-hidden bg-sidebar/95 backdrop-blur-md shadow-2xl md:shadow-none max-w-[90vw]"
          >
            {/* Panel Header */}
            <div className="flex items-center justify-between p-4 pb-3">
              <h2 className="text-sm font-semibold text-foreground">Metric Builder</h2>
              <Button
                variant="ghost"
                size="icon"
                onClick={onToggle}
                className="w-7 h-7 rounded-md hover:bg-muted/80"
              >
                <PanelRightClose className="w-3.5 h-3.5" />
              </Button>
            </div>

            {/* Content */}
            <div className="flex-1 overflow-y-auto px-3 pb-4">
              <MetricBuilder
                metrics={metrics}
                onMetricsChange={onMetricsChange}
                availableColumns={availableColumns}
              />
            </div>
          </motion.aside>
        )}
      </AnimatePresence>
    </>
  );
}
