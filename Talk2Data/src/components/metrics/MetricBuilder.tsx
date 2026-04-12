import { motion, AnimatePresence } from 'framer-motion';
import { Button } from '@/components/ui/button';
import { Plus, Calculator, Info } from 'lucide-react';
import { MetricRow } from './MetricRow';
import type { DerivedMetric } from '@/lib/types';
import { availableColumns } from '@/lib/mockData';

interface MetricBuilderProps {
  metrics: DerivedMetric[];
  onMetricsChange: (metrics: DerivedMetric[]) => void;
}

export function MetricBuilder({ metrics, onMetricsChange }: MetricBuilderProps) {
  const addMetric = () => {
    const newMetric: DerivedMetric = {
      id: `metric-${Date.now()}`,
      name: '',
      formula: '',
      columns: [],
      isValid: false,
    };
    onMetricsChange([...metrics, newMetric]);
  };

  const updateMetric = (id: string, updates: Partial<DerivedMetric>) => {
    onMetricsChange(
      metrics.map((m) => {
        if (m.id !== id) return m;
        const updated = { ...m, ...updates };
        // Simple validation
        updated.isValid = updated.name.length > 0 && updated.formula.length > 0 && updated.columns.length > 0;
        return updated;
      })
    );
  };

  const removeMetric = (id: string) => {
    onMetricsChange(metrics.filter((m) => m.id !== id));
  };

  return (
    <div className="space-y-4">
      {/* Description */}
      <div className="flex items-start gap-2 p-2.5 rounded-lg bg-primary/5 border border-primary/10">
        <Info className="w-3.5 h-3.5 text-primary mt-0.5 shrink-0" />
        <p className="text-[11px] text-muted-foreground leading-relaxed">
          Define custom metrics using column-based formulas. These will be computed dynamically during analysis.
        </p>
      </div>

      {/* Metrics List */}
      <AnimatePresence mode="popLayout">
        {metrics.map((metric, index) => (
          <motion.div
            key={metric.id}
            initial={{ opacity: 0, y: 12, scale: 0.95 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: -12, scale: 0.95 }}
            transition={{ duration: 0.25, delay: index * 0.05 }}
            layout
          >
            <MetricRow
              metric={metric}
              index={index}
              availableColumns={availableColumns}
              onUpdate={(updates) => updateMetric(metric.id, updates)}
              onRemove={() => removeMetric(metric.id)}
            />
          </motion.div>
        ))}
      </AnimatePresence>

      {/* Empty State */}
      {metrics.length === 0 && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="flex flex-col items-center gap-2 py-8 text-center"
        >
          <div className="w-10 h-10 rounded-full bg-muted/50 flex items-center justify-center">
            <Calculator className="w-5 h-5 text-muted-foreground" />
          </div>
          <p className="text-xs text-muted-foreground">
            No custom metrics defined yet.
          </p>
        </motion.div>
      )}

      {/* Add Button */}
      <Button
        variant="outline"
        size="sm"
        onClick={addMetric}
        className="w-full text-xs h-8 gap-1.5 border-dashed hover:border-primary/50 hover:text-primary transition-colors"
      >
        <Plus className="w-3 h-3" />
        Add Metric
      </Button>

      {/* Summary */}
      {metrics.length > 0 && (
        <div className="text-[11px] text-muted-foreground text-center">
          {metrics.filter((m) => m.isValid).length} of {metrics.length} metrics configured
        </div>
      )}
    </div>
  );
}
