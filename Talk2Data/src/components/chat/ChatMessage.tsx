import { useState } from 'react';
import { motion } from 'framer-motion';
import {
  AreaChart, Area, BarChart, Bar, LineChart, Line,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend
} from 'recharts';
import { Sparkles, User, Table2, BarChart3 } from 'lucide-react';
import { SourceTransparency } from './SourceTransparency';
import type { ChatMessage as ChatMessageType } from '@/lib/types';

interface ChatMessageProps {
  message: ChatMessageType;
}

export function ChatMessage({ message }: ChatMessageProps) {
  const [showTable, setShowTable] = useState(false);
  const isUser = message.type === 'user';

  if (isUser) {
    return (
      <div className="flex justify-end">
        <div className="flex items-start gap-2.5 max-w-[85%]">
          <div className="px-4 py-2.5 rounded-2xl rounded-tr-md bg-gradient-to-r from-[oklch(0.50_0.22_280)] to-[oklch(0.55_0.20_290)] text-white shadow-lg">
            <p className="text-sm leading-relaxed">{message.content}</p>
          </div>
          <div className="w-7 h-7 rounded-lg bg-muted/50 flex items-center justify-center shrink-0 border border-border/50">
            <User className="w-3.5 h-3.5 text-muted-foreground" />
          </div>
        </div>
      </div>
    );
  }

  // Assistant message
  return (
    <div className="flex items-start gap-2.5 max-w-full">
      <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-[oklch(0.55_0.22_280)] to-[oklch(0.70_0.18_200)] flex items-center justify-center shrink-0 shadow-md">
        <Sparkles className="w-3.5 h-3.5 text-white" />
      </div>

      <div className="flex-1 min-w-0 space-y-3">
        {/* Narrative */}
        {message.narrative && (
          <div className="p-4 rounded-2xl rounded-tl-md bg-card border border-border/50 shadow-soft">
            <p className="text-sm leading-relaxed text-foreground whitespace-pre-line"
               dangerouslySetInnerHTML={{
                 __html: message.narrative
                   .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
                   .replace(/\*(.*?)\*/g, '<em>$1</em>')
                   .replace(/\n/g, '<br/>')
               }}
            />
          </div>
        )}

        {/* Chart */}
        {message.chartData && message.chartData.length > 0 && (
          <motion.div
            initial={{ opacity: 0, scale: 0.98 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.4, delay: 0.2 }}
            className="p-4 rounded-xl bg-card border border-border/50 shadow-soft"
          >
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-1.5">
                <BarChart3 className="w-3.5 h-3.5 text-primary" />
                <span className="text-xs font-medium text-muted-foreground">Visualization</span>
              </div>
              {message.tableData && (
                <button
                  onClick={() => setShowTable(!showTable)}
                  className="flex items-center gap-1 px-2 py-1 rounded-md text-[11px] text-muted-foreground hover:bg-muted/50 transition-colors"
                >
                  <Table2 className="w-3 h-3" />
                  {showTable ? 'Hide Table' : 'Show Table'}
                </button>
              )}
            </div>
            <div className="h-52">
              <ResponsiveContainer width="100%" height="100%">
                {renderChart(message)}
              </ResponsiveContainer>
            </div>
          </motion.div>
        )}

        {/* Data Table */}
        {showTable && message.tableData && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            transition={{ duration: 0.3 }}
            className="rounded-xl border border-border/50 overflow-hidden shadow-soft"
          >
            <div className="overflow-x-auto">
              <table className="w-full text-xs">
                <thead>
                  <tr className="bg-muted/30">
                    {message.tableData.columns.map((col) => (
                      <th key={col.key} className="px-3 py-2 text-left font-semibold text-muted-foreground whitespace-nowrap border-b border-border/30">
                        {col.label}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {message.tableData.rows.map((row, i) => (
                    <tr key={i} className="hover:bg-muted/20 transition-colors">
                      {message.tableData!.columns.map((col) => (
                        <td key={col.key} className="px-3 py-2 whitespace-nowrap border-b border-border/20 text-foreground">
                          {String(row[col.key])}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </motion.div>
        )}

        {/* Source Transparency */}
        {message.source && (
          <SourceTransparency source={message.source} />
        )}
      </div>
    </div>
  );
}

function renderChart(message: ChatMessageType) {
  const data = message.chartData || [];
  const hasSecondValue = data.some((d) => d.value2 !== undefined);

  const gradientId = `gradient-${message.id}`;
  const gradient2Id = `gradient2-${message.id}`;

  const commonProps = {
    data,
    margin: { top: 5, right: 10, left: -10, bottom: 5 },
  };

  const customTooltipStyle = {
    contentStyle: {
      backgroundColor: 'oklch(0.17 0.04 280)',
      border: '1px solid oklch(0.25 0.05 280)',
      borderRadius: '8px',
      fontSize: '12px',
      color: 'oklch(0.93 0.01 280)',
      boxShadow: '0 4px 12px oklch(0 0 0 / 30%)',
    },
  };

  switch (message.chartType) {
    case 'line':
      return (
        <LineChart {...commonProps}>
          <defs>
            <linearGradient id={gradientId} x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stopColor="oklch(0.55 0.22 280)" />
              <stop offset="100%" stopColor="oklch(0.70 0.18 200)" />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="oklch(0.5 0 0 / 10%)" />
          <XAxis dataKey="name" tick={{ fontSize: 11, fill: 'oklch(0.6 0 0)' }} axisLine={false} tickLine={false} />
          <YAxis tick={{ fontSize: 11, fill: 'oklch(0.6 0 0)' }} axisLine={false} tickLine={false} />
          <Tooltip {...customTooltipStyle} />
          <Line type="monotone" dataKey="value" stroke={`url(#${gradientId})`} strokeWidth={2.5} dot={{ fill: 'oklch(0.55 0.22 280)', r: 3.5 }} activeDot={{ r: 5, fill: 'oklch(0.65 0.22 280)' }} />
        </LineChart>
      );
    case 'area':
      return (
        <AreaChart {...commonProps}>
          <defs>
            <linearGradient id={gradientId} x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="oklch(0.55 0.22 280)" stopOpacity={0.3} />
              <stop offset="100%" stopColor="oklch(0.55 0.22 280)" stopOpacity={0.02} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="oklch(0.5 0 0 / 10%)" />
          <XAxis dataKey="name" tick={{ fontSize: 11, fill: 'oklch(0.6 0 0)' }} axisLine={false} tickLine={false} />
          <YAxis tick={{ fontSize: 11, fill: 'oklch(0.6 0 0)' }} axisLine={false} tickLine={false} />
          <Tooltip {...customTooltipStyle} />
          <Area type="monotone" dataKey="value" stroke="oklch(0.55 0.22 280)" strokeWidth={2} fill={`url(#${gradientId})`} />
        </AreaChart>
      );
    case 'bar':
    default:
      return (
        <BarChart {...commonProps}>
          <defs>
            <linearGradient id={gradientId} x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="oklch(0.55 0.22 280)" />
              <stop offset="100%" stopColor="oklch(0.45 0.20 280)" />
            </linearGradient>
            <linearGradient id={gradient2Id} x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="oklch(0.70 0.18 200)" />
              <stop offset="100%" stopColor="oklch(0.60 0.16 200)" />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="oklch(0.5 0 0 / 10%)" />
          <XAxis dataKey="name" tick={{ fontSize: 11, fill: 'oklch(0.6 0 0)' }} axisLine={false} tickLine={false} />
          <YAxis tick={{ fontSize: 11, fill: 'oklch(0.6 0 0)' }} axisLine={false} tickLine={false} />
          <Tooltip {...customTooltipStyle} />
          {hasSecondValue && <Legend wrapperStyle={{ fontSize: '11px' }} />}
          <Bar dataKey="value" fill={`url(#${gradientId})`} radius={[4, 4, 0, 0]} name={hasSecondValue ? 'Product A' : 'Value'} />
          {hasSecondValue && (
            <Bar dataKey="value2" fill={`url(#${gradient2Id})`} radius={[4, 4, 0, 0]} name="Product B" />
          )}
        </BarChart>
      );
  }
}
