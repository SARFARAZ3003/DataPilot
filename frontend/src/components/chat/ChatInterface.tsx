import { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Textarea } from '@/components/ui/textarea';
import { Button } from '@/components/ui/button';
import { Send, Sparkles, Zap, Brain } from 'lucide-react';
import { ChatMessage } from './ChatMessage';
import { InsightTemplates } from './InsightTemplates';
import type { ChatMessage as ChatMessageType, DerivedMetric, QueryMode } from '@/lib/types';
import { API_BASE_URL } from '@/lib/config';

interface ChatInterfaceProps {
  messages: ChatMessageType[];
  onMessagesChange: (messages: ChatMessageType[]) => void;
  metrics: DerivedMetric[];
}

export function ChatInterface({ messages, onMessagesChange, metrics }: ChatInterfaceProps) {
  const [input, setInput] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [mode, setMode] = useState<QueryMode>('normal');
  const scrollRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isTyping]);

    const executeQuery = async (userMessage: string, currentMessages: ChatMessageType[]) => {
      setIsTyping(true);
      try {
        const historyPayload = currentMessages.map(m => ({ role: m.type, content: m.content || m.narrative || "" }));
        
        const response = await fetch(`${API_BASE_URL}/query/`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            query: userMessage,
            history: historyPayload.slice(-6),
            thread_id: localStorage.getItem('talk2data-thread') || 'default',
            mode: mode,
            derived_metrics: metrics.filter(m => m.isValid).map(m => ({
              id: m.id,
              name: m.name,
              formula: m.formula
            }))
          })
        });
        
        const data = await response.json();
        
        if (!response.ok) throw new Error(data.detail || 'Query failed');
        
        onMessagesChange([...currentMessages, {
          id: `msg-${Date.now()}`,
          type: 'assistant',
          content: '',
          timestamp: new Date(),
          narrative: data.result,
          chartType: data.chartType,
          chartData: data.chartData
        }]);
      } catch (err) {
        const errorMessage = err instanceof Error ? err.message : 'Unknown error occurred';
        onMessagesChange([...currentMessages, {
          id: `msg-${Date.now()}`,
          type: 'assistant',
          content: '',
          timestamp: new Date(),
          narrative: `**Error executing query:** ${errorMessage}`,
        }]);
      } finally {
        setIsTyping(false);
      }
    };

  const handleSend = () => {
    if (!input.trim()) return;

    const userMsg: ChatMessageType = {
      id: `msg-${Date.now()}`,
      type: 'user',
      content: input.trim(),
      timestamp: new Date(),
    };

    const newMessages = [...messages, userMsg];
    onMessagesChange(newMessages);
    executeQuery(input.trim(), newMessages);
    setInput('');

    // Reset textarea height
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
    }
  };

  const handleInsightTemplate = (templateId: string) => {
    const templateLabels: Record<string, string> = {
      'summarize-weekly': 'Summarize Weekly Metrics',
      'compare-products': 'Compare Product A vs B',
      'revenue-drivers': 'Identify Revenue Drivers',
    };

    const userMsg: ChatMessageType = {
      id: `msg-${Date.now()}`,
      type: 'user',
      content: templateLabels[templateId] || templateId,
      timestamp: new Date(),
    };

    const newMessages = [...messages, userMsg];
    onMessagesChange(newMessages);
    executeQuery(userMsg.content, newMessages);
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="flex-1 flex flex-col h-full min-w-0 bg-background/50">
      {/* Messages Area */}
      <ScrollArea className="flex-1 min-h-0 overflow-hidden">
        <div ref={scrollRef} className="max-w-3xl mx-auto px-3 sm:px-4 py-6 space-y-5">
          <AnimatePresence mode="popLayout">
            {messages.map((msg) => (
              <motion.div
                key={msg.id}
                initial={{ opacity: 0, y: 16 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.35, ease: 'easeOut' }}
                layout
              >
                <ChatMessage message={msg} />
              </motion.div>
            ))}
          </AnimatePresence>

          {/* Typing Indicator */}
          <AnimatePresence>
            {isTyping && (
              <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -10 }}
                className="flex items-center gap-2 px-4 py-3"
              >
                <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-[oklch(0.55_0.22_280)] to-[oklch(0.70_0.18_200)] flex items-center justify-center">
                  <Sparkles className="w-3.5 h-3.5 text-white" />
                </div>
                <div className="flex gap-1">
                  {[0, 1, 2].map((i) => (
                    <motion.div
                      key={i}
                      className="w-1.5 h-1.5 rounded-full bg-primary/60"
                      animate={{ y: [0, -5, 0] }}
                      transition={{
                        duration: 0.6,
                        repeat: Infinity,
                        delay: i * 0.15,
                      }}
                    />
                  ))}
                </div>
                <span className="text-xs text-muted-foreground">{mode === 'extended' ? 'Deep analysis in progress (60s+)...' : 'Synthesizing fast response...'}</span>
              </motion.div>
            )}
          </AnimatePresence>
          
          <div ref={messagesEndRef} className="h-4" />
        </div>
      </ScrollArea>

      {/* Bottom Input Area */}
      <div className="border-t border-border/50 bg-background/95 backdrop-blur-md pb-safe">
        <div className="max-w-3xl mx-auto px-3 sm:px-4 py-3 space-y-3">
          {/* Insight Templates */}
          <InsightTemplates onSelect={handleInsightTemplate} />

          {/* Input Bar */}
          <div className="relative flex items-end gap-2">
            <Button
              variant="outline"
              size="icon"
              onClick={() => setMode(m => m === 'normal' ? 'extended' : 'normal')}
              className={`w-9 h-9 rounded-xl shrink-0 transition-colors ${mode === 'extended' ? 'bg-primary/20 border-primary/50 text-primary' : 'bg-muted/30 border-border/50 text-muted-foreground hover:text-foreground'}`}
              title={mode === 'normal' ? "Normal Mode (Fast <15s)" : "Extended Mode (Deep Analysis >60s)"}
            >
              {mode === 'normal' ? <Zap className="w-4 h-4 text-amber-accent" /> : <Brain className="w-4 h-4" />}
            </Button>
            <div className="flex-1 relative">
              <Textarea
                ref={textareaRef}
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Ask anything about your data..."
                className="min-h-[42px] max-h-[120px] resize-none text-sm bg-muted/30 border-border/50 rounded-xl pr-4 py-2.5 focus:border-primary/40 focus:ring-1 focus:ring-primary/20"
                rows={1}
              />
            </div>
            <Button
              onClick={handleSend}
              disabled={!input.trim() || isTyping}
              size="icon"
              className="w-9 h-9 rounded-xl bg-gradient-to-r from-[oklch(0.50_0.22_280)] to-[oklch(0.55_0.20_290)] hover:opacity-90 text-white shrink-0 shadow-lg transition-all disabled:opacity-40"
            >
              <Send className="w-4 h-4" />
            </Button>
          </div>

          <p className="text-[10px] text-muted-foreground text-center">
            AI-generated analysis may contain errors. Always verify critical decisions with raw data.
          </p>
        </div>
      </div>
    </div>
  );
}
