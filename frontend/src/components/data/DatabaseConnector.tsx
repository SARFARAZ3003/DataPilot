import { useState } from 'react';
import { motion } from 'framer-motion';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Link2, Unlink, Loader2, ShieldCheck, AlertCircle } from 'lucide-react';
import type { DatabaseConnection } from '@/lib/types';
import { API_BASE_URL } from '@/lib/config';

interface DatabaseConnectorProps {
  connection: DatabaseConnection;
  onChange: (conn: DatabaseConnection) => void;
}

export function DatabaseConnector({ connection, onChange }: DatabaseConnectorProps) {
  const [uri, setUri] = useState(connection.uri);

  const handleConnect = () => {
    onChange({ ...connection, uri, status: 'connecting' });
    const connectDB = async () => {
      try {
        const response = await fetch(`${API_BASE_URL}/dataset/connect`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ connector_type: 'auto', connection_string: uri })
        });
        const data = await response.json();
        
        if (!response.ok) throw new Error(data.detail || 'Connection failed');
        
        onChange({
          uri,
          status: 'connected',
          database: uri.split('/').pop()?.split('?')[0] || 'database',
          tables: [data.details?.table || 'default_table'],
          columns: data.details?.columns || []
        });
      } catch (err) {
        onChange({ uri, status: 'error', database: undefined, tables: undefined });
      }
    };
    connectDB();
  };

  const handleDisconnect = () => {
    onChange({ uri: '', status: 'disconnected', database: undefined, tables: undefined });
    setUri('');
  };

  const statusConfig = {
    disconnected: { color: 'bg-muted-foreground/40', label: 'Not connected' },
    connecting: { color: 'bg-amber-accent', label: 'Connecting...' },
    connected: { color: 'bg-emerald-accent', label: 'Connected' },
    error: { color: 'bg-destructive', label: 'Error' },
  };

  const status = statusConfig[connection.status];

  return (
    <div className="space-y-3">
      {/* Status */}
      <div className="flex items-center gap-2 p-2.5 rounded-lg bg-muted/30 border border-border/50">
        <span className={`w-2 h-2 rounded-full ${status.color} ${connection.status === 'connecting' ? 'animate-subtle-pulse' : ''}`} />
        <span className="text-xs text-muted-foreground">{status.label}</span>
        {connection.status === 'connected' && (
          <Badge variant="secondary" className="ml-auto text-[10px] h-5">
            <ShieldCheck className="w-3 h-3 mr-1" />
            Secure
          </Badge>
        )}
      </div>

      {/* URI Input */}
      <div className="space-y-1.5">
        <label className="text-xs font-medium text-muted-foreground">Connection URI</label>
        <Input
          placeholder="postgresql://user:pass@host/db, mongodb+srv://..."
          value={uri}
          onChange={(e) => setUri(e.target.value)}
          disabled={connection.status === 'connected'}
          className="text-xs h-9 bg-muted/20 border-border/50 focus:border-primary/50 font-mono"
        />
        <p className="text-[10px] text-muted-foreground">
          Supports PostgreSQL, MySQL, MongoDB, SQLite, and more
        </p>
      </div>

      {/* Connect / Disconnect */}
      {connection.status === 'connected' ? (
        <Button
          variant="outline"
          size="sm"
          onClick={handleDisconnect}
          className="w-full text-xs h-8 gap-1.5 hover:border-destructive/50 hover:text-destructive"
        >
          <Unlink className="w-3 h-3" />
          Disconnect
        </Button>
      ) : (
        <Button
          size="sm"
          onClick={handleConnect}
          disabled={!uri || connection.status === 'connecting'}
          className="w-full text-xs h-8 gap-1.5 bg-gradient-to-r from-[oklch(0.50_0.22_280)] to-[oklch(0.55_0.20_290)] hover:opacity-90 text-white"
        >
          {connection.status === 'connecting' ? (
            <Loader2 className="w-3 h-3 animate-spin" />
          ) : (
            <Link2 className="w-3 h-3" />
          )}
          {connection.status === 'connecting' ? 'Connecting...' : 'Connect'}
        </Button>
      )}

      {/* Connected State - Show Tables */}
      {connection.status === 'connected' && connection.tables && (
        <motion.div
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3 }}
          className="space-y-2"
        >
          <div className="flex items-center gap-1.5 text-xs text-muted-foreground">
            <AlertCircle className="w-3 h-3" />
            <span>Database: <strong className="text-foreground">{connection.database}</strong></span>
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
