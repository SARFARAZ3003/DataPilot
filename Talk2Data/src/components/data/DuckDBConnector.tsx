import { motion } from 'framer-motion';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { HardDrive, Globe, Loader2, FolderOpen, Table2 } from 'lucide-react';
import type { DuckDBConnection } from '@/lib/types';

interface DuckDBConnectorProps {
  connection: DuckDBConnection;
  onChange: (conn: DuckDBConnection) => void;
}

export function DuckDBConnector({ connection, onChange }: DuckDBConnectorProps) {
  const handleModeToggle = (mode: 'local' | 'wasm') => {
    onChange({ ...connection, mode, status: 'disconnected', tables: undefined });
  };

  const handleConnect = () => {
    onChange({ ...connection, status: 'connecting' });
    setTimeout(() => {
      onChange({
        ...connection,
        status: 'connected',
        filePath: connection.mode === 'local' ? 'analytics.duckdb' : 'In-Browser (Wasm)',
        tables: ['sales_transactions', 'weekly_metrics_summary', 'products', 'customers'],
      });
    }, 1200);
  };

  const statusConfig = {
    disconnected: { color: 'bg-muted-foreground/40', label: 'Not connected' },
    connecting: { color: 'bg-amber-accent', label: 'Initializing...' },
    connected: { color: 'bg-emerald-accent', label: 'Active' },
    error: { color: 'bg-destructive', label: 'Error' },
  };

  const status = statusConfig[connection.status];

  return (
    <div className="space-y-3">
      {/* Status */}
      <div className="flex items-center gap-2 p-2.5 rounded-lg bg-muted/30 border border-border/50">
        <span className={`w-2 h-2 rounded-full ${status.color} ${connection.status === 'connecting' ? 'animate-subtle-pulse' : ''}`} />
        <span className="text-xs text-muted-foreground">{status.label}</span>
      </div>

      {/* Mode Toggle */}
      <div className="space-y-1.5">
        <label className="text-xs font-medium text-muted-foreground">Engine Mode</label>
        <div className="grid grid-cols-2 gap-2">
          <button
            onClick={() => handleModeToggle('local')}
            className={`flex items-center gap-2 p-2.5 rounded-lg border text-xs transition-all ${
              connection.mode === 'local'
                ? 'border-primary/50 bg-primary/5 text-primary shadow-sm'
                : 'border-border/50 bg-muted/20 text-muted-foreground hover:bg-muted/40'
            }`}
          >
            <HardDrive className="w-3.5 h-3.5" />
            <div className="text-left">
              <div className="font-medium">Local</div>
              <div className="text-[10px] opacity-70">File-based</div>
            </div>
          </button>
          <button
            onClick={() => handleModeToggle('wasm')}
            className={`flex items-center gap-2 p-2.5 rounded-lg border text-xs transition-all ${
              connection.mode === 'wasm'
                ? 'border-primary/50 bg-primary/5 text-primary shadow-sm'
                : 'border-border/50 bg-muted/20 text-muted-foreground hover:bg-muted/40'
            }`}
          >
            <Globe className="w-3.5 h-3.5" />
            <div className="text-left">
              <div className="font-medium">Wasm</div>
              <div className="text-[10px] opacity-70">In-browser</div>
            </div>
          </button>
        </div>
      </div>

      {/* File path display for local mode */}
      {connection.mode === 'local' && connection.status !== 'connected' && (
        <Button
          variant="outline"
          size="sm"
          className="w-full text-xs h-8 gap-1.5 border-dashed"
        >
          <FolderOpen className="w-3 h-3" />
          Select .duckdb file
        </Button>
      )}

      {/* Connect Button */}
      {connection.status !== 'connected' && (
        <Button
          size="sm"
          onClick={handleConnect}
          disabled={connection.status === 'connecting'}
          className="w-full text-xs h-8 gap-1.5 bg-gradient-to-r from-[oklch(0.50_0.22_280)] to-[oklch(0.55_0.20_290)] hover:opacity-90 text-white"
        >
          {connection.status === 'connecting' ? (
            <Loader2 className="w-3 h-3 animate-spin" />
          ) : (
            <HardDrive className="w-3 h-3" />
          )}
          {connection.status === 'connecting'
            ? 'Initializing...'
            : `Start ${connection.mode === 'wasm' ? 'Wasm' : 'Local'} Engine`}
        </Button>
      )}

      {/* Connected State */}
      {connection.status === 'connected' && connection.tables && (
        <motion.div
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3 }}
          className="space-y-2"
        >
          <div className="flex items-center gap-1.5 text-xs text-muted-foreground">
            <Table2 className="w-3 h-3" />
            <span>Tables ({connection.tables.length})</span>
          </div>
          <div className="flex flex-wrap gap-1.5">
            {connection.tables.map((table) => (
              <Badge key={table} variant="outline" className="text-[10px] h-5 font-mono">
                {table}
              </Badge>
            ))}
          </div>
        </motion.div>
      )}
    </div>
  );
}
