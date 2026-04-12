import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { X, CheckCircle2, AlertCircle } from 'lucide-react';
import type { DerivedMetric } from '@/lib/types';

interface MetricRowProps {
  metric: DerivedMetric;
  index: number;
  availableColumns: string[];
  onUpdate: (updates: Partial<DerivedMetric>) => void;
  onRemove: () => void;
}

export function MetricRow({ metric, index, availableColumns, onUpdate, onRemove }: MetricRowProps) {
  const toggleColumn = (col: string) => {
    const columns = metric.columns.includes(col)
      ? metric.columns.filter((c) => c !== col)
      : [...metric.columns, col];
    onUpdate({ columns });
  };

  return (
    <div className="p-3 rounded-xl border border-border/50 bg-card/50 space-y-2.5 shadow-soft relative group">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-1.5">
          <span className="w-5 h-5 rounded-md bg-primary/10 text-primary text-[10px] font-semibold flex items-center justify-center">
            {index + 1}
          </span>
          {metric.isValid ? (
            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-accent" />
          ) : (
            <AlertCircle className="w-3.5 h-3.5 text-amber-accent" />
          )}
        </div>
        <button
          onClick={onRemove}
          className="w-5 h-5 rounded-md flex items-center justify-center opacity-0 group-hover:opacity-100 hover:bg-destructive/10 transition-all"
        >
          <X className="w-3 h-3 text-muted-foreground hover:text-destructive" />
        </button>
      </div>

      {/* Metric Name */}
      <div className="space-y-1">
        <label className="text-[11px] font-medium text-muted-foreground">Name</label>
        <Input
          placeholder="e.g., Profit Margin"
          value={metric.name}
          onChange={(e) => onUpdate({ name: e.target.value })}
          className="text-xs h-8 bg-muted/20 border-border/40"
        />
      </div>

      {/* Formula */}
      <div className="space-y-1">
        <label className="text-[11px] font-medium text-muted-foreground">Formula</label>
        <Input
          placeholder="e.g., (revenue - cost) / revenue"
          value={metric.formula}
          onChange={(e) => onUpdate({ formula: e.target.value })}
          className="text-xs h-8 bg-muted/20 border-border/40 font-mono"
        />
      </div>

      {/* Column Selection */}
      <div className="space-y-1.5">
        <label className="text-[11px] font-medium text-muted-foreground">
          Columns ({metric.columns.length} selected)
        </label>
        <div className="flex flex-wrap gap-1 max-h-20 overflow-y-auto">
          {availableColumns.slice(0, 12).map((col) => (
            <button
              key={col}
              onClick={() => toggleColumn(col)}
              className={`px-1.5 py-0.5 rounded text-[10px] font-mono border transition-all ${
                metric.columns.includes(col)
                  ? 'bg-primary/10 border-primary/30 text-primary'
                  : 'bg-muted/20 border-border/30 text-muted-foreground hover:bg-muted/40'
              }`}
            >
              {col}
            </button>
          ))}
        </div>
        {metric.columns.length > 0 && (
          <div className="flex flex-wrap gap-1 pt-1">
            {metric.columns.map((col) => (
              <Badge key={col} variant="secondary" className="text-[10px] h-4 gap-1">
                {col}
                <X
                  className="w-2.5 h-2.5 cursor-pointer hover:text-destructive"
                  onClick={() => toggleColumn(col)}
                />
              </Badge>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
