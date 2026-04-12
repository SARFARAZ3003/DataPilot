import { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { motion } from 'framer-motion';
import {
  AreaChart, Area, BarChart, Bar, LineChart, Line,
  PieChart, Pie, Cell,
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
          <div className="p-4 rounded-2xl rounded-tl-md bg-card border border-border/50 shadow-soft max-w-none">
            <ReactMarkdown
              remarkPlugins={[remarkGfm]}
              components={{
                p: ({ children }) => <p className="text-sm leading-relaxed text-foreground mb-3 last:mb-0">{children}</p>,
                strong: ({ children }) => <strong className="font-semibold text-foreground">{children}</strong>,
                em: ({ children }) => <em className="italic text-foreground/90">{children}</em>,
                h1: ({ children }) => <h1 className="text-lg font-bold text-foreground mt-4 mb-2">{children}</h1>,
                h2: ({ children }) => <h2 className="text-base font-bold text-foreground mt-4 mb-2">{children}</h2>,
                h3: ({ children }) => <h3 className="text-sm font-bold text-foreground mt-3 mb-1.5">{children}</h3>,
                ul: ({ children }) => <ul className="list-disc pl-5 space-y-1 my-2 text-sm text-foreground">{children}</ul>,
                ol: ({ children }) => <ol className="list-decimal pl-5 space-y-1 my-2 text-sm text-foreground">{children}</ol>,
                li: ({ children }) => <li className="text-sm leading-relaxed text-foreground">{children}</li>,
                blockquote: ({ children }) => (
                  <blockquote className="border-l-2 border-primary/50 pl-3 my-3 text-sm text-muted-foreground italic">{children}</blockquote>
                ),
                a: ({ href, children }) => (
                  <a href={href} target="_blank" rel="noopener noreferrer" className="text-primary underline underline-offset-2 hover:text-primary/80">{children}</a>
                ),
                hr: () => <hr className="my-4 border-border/30" />,
                pre: ({ children }) => (
                  <pre className="rounded-lg bg-[oklch(0.13_0.03_280)] p-3 overflow-x-auto my-3 text-xs">{children}</pre>
                ),
                code: ({ children, className }) => {
                  if (className) {
                    return <code className="text-xs text-[oklch(0.80_0.12_200)] font-mono">{children}</code>;
                  }
                  return <code className="px-1.5 py-0.5 rounded-md bg-muted/50 text-xs font-mono text-primary">{children}</code>;
                },
                table: ({ children }) => (
                  <div className="overflow-x-auto my-3 rounded-lg border border-border/40">
                    <table className="w-full text-xs border-collapse">{children}</table>
                  </div>
                ),
                thead: ({ children }) => (
                  <thead className="bg-muted/40">{children}</thead>
                ),
                tbody: ({ children }) => (
                  <tbody className="divide-y divide-border/30">{children}</tbody>
                ),
                tr: ({ children }) => (
                  <tr className="hover:bg-muted/20 transition-colors">{children}</tr>
                ),
                th: ({ children }) => (
                  <th className="px-3 py-2.5 text-left font-semibold text-muted-foreground whitespace-nowrap border-b border-border/40 text-[11px] uppercase tracking-wider">{children}</th>
                ),
                td: ({ children }) => (
                  <td className="px-3 py-2 whitespace-nowrap text-foreground border-b border-border/20">{children}</td>
                ),
              }}
            >
              {message.narrative}
            </ReactMarkdown>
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

// Recharts uses SVG which does NOT support oklch() colors — must use hex/rgb/hsl
const CHART_COLORS = ['#7c3aed', '#06b6d4', '#f59e0b', '#10b981', '#ef4444', '#ec4899', '#8b5cf6', '#14b8a6'];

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
      backgroundColor: '#1a1625',
      border: '1px solid #2d2640',
      borderRadius: '8px',
      fontSize: '12px',
      color: '#e8e4f0',
      boxShadow: '0 4px 12px rgba(0,0,0,0.3)',
    },
  };

  // Normalize chart type for flexible matching
  const chartType = (message.chartType || 'bar').toLowerCase().replace(/[_\s-]/g, '');

  switch (chartType) {
    case 'line':
    case 'linechart':
      return (
        <LineChart {...commonProps}>
          <defs>
            <linearGradient id={gradientId} x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stopColor="#7c3aed" />
              <stop offset="100%" stopColor="#06b6d4" />
            </linearGradient>
            <linearGradient id={gradient2Id} x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stopColor="#f59e0b" />
              <stop offset="100%" stopColor="#10b981" />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(128,128,128,0.1)" />
          <XAxis dataKey="name" tick={{ fontSize: 11, fill: '#999' }} axisLine={false} tickLine={false} />
          <YAxis tick={{ fontSize: 11, fill: '#999' }} axisLine={false} tickLine={false} />
          <Tooltip {...customTooltipStyle} />
          {hasSecondValue && <Legend wrapperStyle={{ fontSize: '11px' }} />}
          <Line type="monotone" dataKey="value" stroke={`url(#${gradientId})`} strokeWidth={2.5} dot={{ fill: '#7c3aed', r: 3.5 }} activeDot={{ r: 5, fill: '#8b5cf6' }} name={hasSecondValue ? 'Series A' : 'Value'} />
          {hasSecondValue && (
            <Line type="monotone" dataKey="value2" stroke={`url(#${gradient2Id})`} strokeWidth={2.5} dot={{ fill: '#f59e0b', r: 3.5 }} activeDot={{ r: 5, fill: '#fbbf24' }} name="Series B" />
          )}
        </LineChart>
      );
    case 'area':
    case 'areachart':
      return (
        <AreaChart {...commonProps}>
          <defs>
            <linearGradient id={gradientId} x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#7c3aed" stopOpacity={0.3} />
              <stop offset="100%" stopColor="#7c3aed" stopOpacity={0.02} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(128,128,128,0.1)" />
          <XAxis dataKey="name" tick={{ fontSize: 11, fill: '#999' }} axisLine={false} tickLine={false} />
          <YAxis tick={{ fontSize: 11, fill: '#999' }} axisLine={false} tickLine={false} />
          <Tooltip {...customTooltipStyle} />
          <Area type="monotone" dataKey="value" stroke="#7c3aed" strokeWidth={2} fill={`url(#${gradientId})`} />
        </AreaChart>
      );
    case 'pie':
    case 'piechart':
    case 'donut':
    case 'donutchart':
      return (
        <PieChart>
          <Pie
            data={data}
            cx="50%"
            cy="50%"
            innerRadius={chartType.includes('donut') ? 50 : 0}
            outerRadius={80}
            dataKey="value"
            nameKey="name"
            label={({ name, percent }: { name?: string; percent?: number }) => `${name ?? ''} ${((percent ?? 0) * 100).toFixed(0)}%`}
            labelLine={false}
          >
            {data.map((_entry, index) => (
              <Cell key={`cell-${index}`} fill={CHART_COLORS[index % CHART_COLORS.length]} />
            ))}
          </Pie>
          <Tooltip {...customTooltipStyle} />
          <Legend wrapperStyle={{ fontSize: '11px' }} />
        </PieChart>
      );
    case 'bar':
    case 'barchart':
    default:
      return (
        <BarChart {...commonProps}>
          <defs>
            <linearGradient id={gradientId} x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#7c3aed" />
              <stop offset="100%" stopColor="#5b21b6" />
            </linearGradient>
            <linearGradient id={gradient2Id} x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#06b6d4" />
              <stop offset="100%" stopColor="#0891b2" />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(128,128,128,0.1)" />
          <XAxis dataKey="name" tick={{ fontSize: 11, fill: '#999' }} axisLine={false} tickLine={false} />
          <YAxis tick={{ fontSize: 11, fill: '#999' }} axisLine={false} tickLine={false} />
          <Tooltip {...customTooltipStyle} />
          {hasSecondValue && <Legend wrapperStyle={{ fontSize: '11px' }} />}
          <Bar dataKey="value" fill={`url(#${gradientId})`} radius={[4, 4, 0, 0]} name={hasSecondValue ? 'Series A' : 'Value'} />
          {hasSecondValue && (
            <Bar dataKey="value2" fill={`url(#${gradient2Id})`} radius={[4, 4, 0, 0]} name="Series B" />
          )}
        </BarChart>
      );
  }
}
