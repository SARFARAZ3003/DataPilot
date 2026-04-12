import { useState, useEffect } from 'react';
import { TooltipProvider } from '@/components/ui/tooltip';
import { Header } from '@/components/layout/Header';
import { Sidebar } from '@/components/layout/Sidebar';
import { RightPanel } from '@/components/layout/RightPanel';
import { ChatInterface } from '@/components/chat/ChatInterface';
import { defaultDataSource, defaultMetrics } from '@/lib/mockData';
import type { Theme, DataSource, DerivedMetric, ChatMessage } from '@/lib/types';

function App() {
  // Theme state
  const [theme, setTheme] = useState<Theme>(() => {
    const saved = localStorage.getItem('talk2data-theme');
    return (saved as Theme) || 'dark';
  });

  // Panel state (responsive defaults)
  const isDesktop = typeof window !== 'undefined' && window.innerWidth >= 768;
  const [sidebarOpen, setSidebarOpen] = useState(isDesktop);
  const [rightPanelOpen, setRightPanelOpen] = useState(isDesktop);

  // Data state
  const [dataSource, setDataSource] = useState<DataSource>(defaultDataSource);
  const [metrics, setMetrics] = useState<DerivedMetric[]>(defaultMetrics);
  const [messages, setMessages] = useState<ChatMessage[]>([{
    id: `msg-welcome`,
    type: 'assistant',
    content: '',
    timestamp: new Date(),
    narrative: "Welcome to **Seamless Talk-to-Data**! I'm your AI analytics assistant. Connect a data source from the sidebar and ask me anything about your data."
  }]);

  // Apply theme
  useEffect(() => {
    const root = document.documentElement;
    if (theme === 'dark') {
      root.classList.add('dark');
    } else {
      root.classList.remove('dark');
    }
    localStorage.setItem('talk2data-theme', theme);
  }, [theme]);

  const toggleTheme = () => {
    setTheme((prev) => (prev === 'dark' ? 'light' : 'dark'));
  };

  const handleNewChat = () => {
    const newThreadId = `thread-${Date.now()}`;
    localStorage.setItem('talk2data-thread', newThreadId);
    setMessages([{
      id: `msg-welcome-${Date.now()}`,
      type: 'assistant',
      content: '',
      timestamp: new Date(),
      narrative: "Welcome to **Seamless Talk-to-Data**! I'm your AI analytics assistant. Connect a data source from the sidebar and ask me anything about your data."
    }]);
  };

  return (
    <TooltipProvider>
      <div className="h-screen w-screen flex flex-col overflow-hidden bg-background">
        {/* Header */}
        <Header
          theme={theme}
          onToggleTheme={toggleTheme}
          onNewChat={handleNewChat}
          sidebarOpen={sidebarOpen}
          rightPanelOpen={rightPanelOpen}
          onToggleSidebar={() => setSidebarOpen(!sidebarOpen)}
          onToggleRightPanel={() => setRightPanelOpen(!rightPanelOpen)}
        />

        {/* Main Content */}
        <div className="flex-1 flex overflow-hidden relative">
          {/* Mobile Overlay Backgrounds */}
          <div 
            className={`md:hidden fixed inset-0 z-30 bg-background/80 backdrop-blur-sm transition-opacity ${sidebarOpen || rightPanelOpen ? 'opacity-100' : 'opacity-0 pointer-events-none'}`} 
            onClick={() => {
              setSidebarOpen(false);
              setRightPanelOpen(false);
            }} 
          />

          {/* Left Sidebar */}
          <Sidebar
            open={sidebarOpen}
            onToggle={() => setSidebarOpen(!sidebarOpen)}
            dataSource={dataSource}
            onDataSourceChange={setDataSource}
          />

          {/* Center Chat */}
          <ChatInterface
            messages={messages}
            onMessagesChange={setMessages}
            metrics={metrics}
          />

          {/* Right Panel */}
          <RightPanel
            open={rightPanelOpen}
            onToggle={() => setRightPanelOpen(!rightPanelOpen)}
            metrics={metrics}
            onMetricsChange={setMetrics}
            availableColumns={
              dataSource.type === 'csv'
                ? dataSource.csv.columns || []
                : dataSource.database.columns || []
            }
          />
        </div>
      </div>
    </TooltipProvider>
  );
}

export default App;
