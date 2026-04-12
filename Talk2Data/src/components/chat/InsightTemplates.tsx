import { motion } from 'framer-motion';
import { BarChart3, GitCompare, TrendingUp } from 'lucide-react';

interface InsightTemplatesProps {
  onSelect: (templateId: string) => void;
}

const templates = [
  {
    id: 'summarize-weekly',
    label: 'Summarize Weekly Metrics',
    icon: BarChart3,
    color: 'from-[oklch(0.55_0.22_280)] to-[oklch(0.50_0.20_290)]',
  },
  {
    id: 'compare-products',
    label: 'Compare Product A vs B',
    icon: GitCompare,
    color: 'from-[oklch(0.70_0.18_200)] to-[oklch(0.65_0.16_210)]',
  },
  {
    id: 'revenue-drivers',
    label: 'Identify Revenue Drivers',
    icon: TrendingUp,
    color: 'from-[oklch(0.65_0.17_155)] to-[oklch(0.60_0.15_165)]',
  },
];

export function InsightTemplates({ onSelect }: InsightTemplatesProps) {
  return (
    <div className="flex gap-2 overflow-x-auto pb-1 scrollbar-none">
      {templates.map((tmpl, index) => (
        <motion.button
          key={tmpl.id}
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3, delay: index * 0.08 }}
          onClick={() => onSelect(tmpl.id)}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-full border border-border/50 bg-card/80 hover:bg-muted/60 text-xs text-muted-foreground hover:text-foreground transition-all whitespace-nowrap shadow-sm hover:shadow-md group shrink-0"
        >
          <div className={`w-4 h-4 rounded-full bg-gradient-to-br ${tmpl.color} flex items-center justify-center group-hover:scale-110 transition-transform`}>
            <tmpl.icon className="w-2.5 h-2.5 text-white" />
          </div>
          {tmpl.label}
        </motion.button>
      ))}
    </div>
  );
}
