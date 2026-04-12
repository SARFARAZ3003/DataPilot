import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Badge } from '@/components/ui/badge';
import { ChevronDown, ChevronUp, Code2, Clock, Database, Zap } from 'lucide-react';
import type { SourceInfo } from '@/lib/types';

interface SourceTransparencyProps {
  source: SourceInfo;
}

export function SourceTransparency({ source }: SourceTransparencyProps) {
  const [expanded, setExpanded] = useState(false);

  const sourceIcons: Record<string, string> = {
    mongodb: '🍃',
    duckdb: '🦆',
    csv: '📄',
  };

  return (
    <div className="rounded-xl border border-border/40 overflow-hidden">
      {/* Toggle Header */}
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full flex items-center justify-between px-3 py-2 hover:bg-muted/30 transition-colors"
      >
        <div className="flex items-center gap-2">
          <Code2 className="w-3.5 h-3.5 text-muted-foreground" />
          <span className="text-[11px] font-medium text-muted-foreground">Source Transparency</span>
          <Badge variant="outline" className="text-[10px] h-4 gap-1">
            <span>{sourceIcons[source.dataSource]}</span>
            {source.queryType}
          </Badge>
        </div>
        <div className="flex items-center gap-2">
          <div className="flex items-center gap-1 text-[10px] text-muted-foreground">
            <Clock className="w-3 h-3" />
            {source.executionTime}ms
          </div>
          {expanded ? (
            <ChevronUp className="w-3.5 h-3.5 text-muted-foreground" />
          ) : (
            <ChevronDown className="w-3.5 h-3.5 text-muted-foreground" />
          )}
        </div>
      </button>

      {/* Expandable Content */}
      <AnimatePresence>
        {expanded && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.25 }}
            className="overflow-hidden"
          >
            <div className="px-3 pb-3 space-y-2.5 border-t border-border/30 pt-2.5">
              {/* Data Source Badge */}
              <div className="flex items-center gap-2">
                <Database className="w-3 h-3 text-muted-foreground" />
                <span className="text-[11px] text-muted-foreground">Source:</span>
                <span className="text-[11px] font-medium text-foreground">{source.sourceName}</span>
              </div>

              {/* Query */}
              <div className="space-y-1">
                <div className="flex items-center gap-1.5 text-[11px] text-muted-foreground">
                  <Zap className="w-3 h-3" />
                  Generated Query:
                </div>
                <div className="rounded-lg bg-[oklch(0.13_0.03_280)] p-3 overflow-x-auto">
                  <pre className="code-block text-[oklch(0.80_0.12_200)] whitespace-pre-wrap break-words">
                    {source.query}
                  </pre>
                </div>
              </div>

              {/* Performance */}
              <div className="flex items-center gap-3 text-[10px] text-muted-foreground">
                <div className="flex items-center gap-1">
                  <div className={`w-1.5 h-1.5 rounded-full ${
                    source.executionTime < 50 ? 'bg-emerald-accent' :
                    source.executionTime < 100 ? 'bg-amber-accent' : 'bg-destructive'
                  }`} />
                  {source.executionTime < 50 ? 'Fast' :
                   source.executionTime < 100 ? 'Normal' : 'Slow'} execution
                </div>
                <span>·</span>
                <span>{source.queryType} query</span>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
