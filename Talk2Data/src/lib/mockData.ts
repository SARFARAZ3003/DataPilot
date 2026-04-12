import type { ChatMessage, DerivedMetric, DataSource } from './types';

// ===== Available Columns (mock schema) =====
export const availableColumns = [
  'product_id', 'product_name', 'category', 'brand',
  'sales', 'revenue', 'cost', 'profit', 'margin',
  'quantity', 'price', 'discount',
  'date', 'month', 'week', 'year',
  'region', 'store_id', 'customer_id',
  'rating', 'reviews', 'returns',
];

// ===== Default Metrics =====
export const defaultMetrics: DerivedMetric[] = [
  {
    id: 'metric-1',
    name: 'Profit Margin',
    formula: '(revenue - cost) / revenue',
    columns: ['revenue', 'cost'],
    isValid: true,
  },
  {
    id: 'metric-2',
    name: 'Avg Order Value',
    formula: 'revenue / quantity',
    columns: ['revenue', 'quantity'],
    isValid: true,
  },
];

// ===== Default Data Source State =====
export const defaultDataSource: DataSource = {
  type: 'mongodb',
  mongodb: {
    uri: '',
    status: 'disconnected',
  },
  duckdb: {
    mode: 'local',
    status: 'disconnected',
  },
  csv: {
    file: null,
    fileName: '',
    fileSize: 0,
    status: 'idle',
    uploadProgress: 0,
  },
};

// ===== Mock Chat Messages =====
export const mockMessages: ChatMessage[] = [
  {
    id: 'msg-1',
    type: 'assistant',
    content: '',
    timestamp: new Date('2026-04-11T10:00:00'),
    narrative: "Welcome to **Seamless Talk-to-Data**! I'm your AI analytics assistant. Connect a data source from the sidebar and ask me anything about your data. I can generate insights, create visualizations, and help you discover patterns in your datasets.",
  },
  {
    id: 'msg-2',
    type: 'user',
    content: 'Show me the weekly revenue trend for the last 8 weeks',
    timestamp: new Date('2026-04-11T10:02:00'),
  },
  {
    id: 'msg-3',
    type: 'assistant',
    content: '',
    timestamp: new Date('2026-04-11T10:02:05'),
    narrative: "Here's your **weekly revenue trend** for the past 8 weeks. Revenue shows a strong upward trajectory with a **23.4% overall growth**. Week 6 saw a notable spike likely driven by promotional campaigns. The last two weeks maintain this elevated baseline, suggesting sustained momentum.",
    chartType: 'area',
    chartData: [
      { name: 'W1', value: 42500 },
      { name: 'W2', value: 45200 },
      { name: 'W3', value: 43800 },
      { name: 'W4', value: 48900 },
      { name: 'W5', value: 51200 },
      { name: 'W6', value: 58700 },
      { name: 'W7', value: 55300 },
      { name: 'W8', value: 52400 },
    ],
    tableData: {
      columns: [
        { key: 'week', label: 'Week' },
        { key: 'revenue', label: 'Revenue ($)' },
        { key: 'orders', label: 'Orders' },
        { key: 'aov', label: 'Avg Order Value' },
        { key: 'growth', label: 'WoW Growth' },
      ],
      rows: [
        { week: 'Week 1', revenue: 42500, orders: 312, aov: '$136.22', growth: '—' },
        { week: 'Week 2', revenue: 45200, orders: 328, aov: '$137.80', growth: '+6.4%' },
        { week: 'Week 3', revenue: 43800, orders: 305, aov: '$143.61', growth: '-3.1%' },
        { week: 'Week 4', revenue: 48900, orders: 340, aov: '$143.82', growth: '+11.6%' },
        { week: 'Week 5', revenue: 51200, orders: 352, aov: '$145.45', growth: '+4.7%' },
        { week: 'Week 6', revenue: 58700, orders: 398, aov: '$147.49', growth: '+14.6%' },
        { week: 'Week 7', revenue: 55300, orders: 375, aov: '$147.47', growth: '-5.8%' },
        { week: 'Week 8', revenue: 52400, orders: 360, aov: '$145.56', growth: '-5.2%' },
      ],
    },
    source: {
      query: `SELECT 
  DATE_TRUNC('week', order_date) AS week,
  SUM(revenue) AS total_revenue,
  COUNT(DISTINCT order_id) AS orders,
  ROUND(SUM(revenue) / COUNT(DISTINCT order_id), 2) AS avg_order_value
FROM sales_transactions
WHERE order_date >= CURRENT_DATE - INTERVAL '8 weeks'
GROUP BY DATE_TRUNC('week', order_date)
ORDER BY week ASC;`,
      queryType: 'SQL',
      dataSource: 'duckdb',
      sourceName: 'sales_transactions (DuckDB Local)',
      executionTime: 47,
    },
  },
  {
    id: 'msg-4',
    type: 'user',
    content: 'Compare Product A vs Product B sales performance',
    timestamp: new Date('2026-04-11T10:05:00'),
  },
  {
    id: 'msg-5',
    type: 'assistant',
    content: '',
    timestamp: new Date('2026-04-11T10:05:08'),
    narrative: "**Product A vs Product B** comparison reveals interesting dynamics. Product A leads in total revenue by **18.3%**, but Product B has a higher profit margin (**34.2% vs 28.7%**). Product B also shows stronger customer ratings (4.6 vs 4.2), indicating higher customer satisfaction despite lower volume.",
    chartType: 'bar',
    chartData: [
      { name: 'Revenue', value: 124500, value2: 105200 },
      { name: 'Units Sold', value: 890, value2: 720 },
      { name: 'Profit', value: 35730, value2: 35978 },
      { name: 'Returns', value: 45, value2: 28 },
    ],
    tableData: {
      columns: [
        { key: 'metric', label: 'Metric' },
        { key: 'productA', label: 'Product A' },
        { key: 'productB', label: 'Product B' },
        { key: 'diff', label: 'Difference' },
      ],
      rows: [
        { metric: 'Total Revenue', productA: '$124,500', productB: '$105,200', diff: '+$19,300' },
        { metric: 'Units Sold', productA: 890, productB: 720, diff: '+170' },
        { metric: 'Profit Margin', productA: '28.7%', productB: '34.2%', diff: '-5.5pp' },
        { metric: 'Avg Rating', productA: 4.2, productB: 4.6, diff: '-0.4' },
        { metric: 'Return Rate', productA: '5.1%', productB: '3.9%', diff: '+1.2pp' },
      ],
    },
    source: {
      query: `db.products.aggregate([
  { $match: { product_name: { $in: ["Product A", "Product B"] } } },
  { $group: {
      _id: "$product_name",
      total_revenue: { $sum: "$revenue" },
      units_sold: { $sum: "$quantity" },
      avg_profit_margin: { $avg: "$profit_margin" },
      avg_rating: { $avg: "$rating" },
      total_returns: { $sum: "$returns" }
  }},
  { $sort: { total_revenue: -1 } }
])`,
      queryType: 'NoSQL',
      dataSource: 'mongodb',
      sourceName: 'analytics_db.products (MongoDB)',
      executionTime: 128,
    },
  },
];

// ===== Insight Template Responses =====
export const insightResponses: Record<string, ChatMessage> = {
  'summarize-weekly': {
    id: '',
    type: 'assistant',
    content: '',
    timestamp: new Date(),
    narrative: "**Weekly Metrics Summary** — This week showed strong performance across key indicators. Total revenue reached **$52,400** (+3.2% WoW), driven primarily by Electronics and Home & Garden categories. Customer acquisition cost decreased by **8.1%** to $24.30, while Average Order Value held steady at $145.56. Notable highlight: return rates dropped to an all-time low of **2.8%**.",
    chartType: 'line',
    chartData: [
      { name: 'Mon', value: 7200 },
      { name: 'Tue', value: 8100 },
      { name: 'Wed', value: 7800 },
      { name: 'Thu', value: 8500 },
      { name: 'Fri', value: 9200 },
      { name: 'Sat', value: 6400 },
      { name: 'Sun', value: 5200 },
    ],
    tableData: {
      columns: [
        { key: 'metric', label: 'Metric' },
        { key: 'current', label: 'This Week' },
        { key: 'previous', label: 'Last Week' },
        { key: 'change', label: 'Change' },
      ],
      rows: [
        { metric: 'Total Revenue', current: '$52,400', previous: '$50,800', change: '+3.2%' },
        { metric: 'Orders', current: 360, previous: 348, change: '+3.4%' },
        { metric: 'AOV', current: '$145.56', previous: '$145.98', change: '-0.3%' },
        { metric: 'CAC', current: '$24.30', previous: '$26.44', change: '-8.1%' },
        { metric: 'Return Rate', current: '2.8%', previous: '3.1%', change: '-0.3pp' },
      ],
    },
    source: {
      query: `SELECT 
  metric_name,
  current_week_value,
  previous_week_value,
  ROUND((current_week_value - previous_week_value) / previous_week_value * 100, 1) AS pct_change
FROM weekly_metrics_summary
WHERE week = CURRENT_DATE - INTERVAL '0 weeks'
ORDER BY metric_name;`,
      queryType: 'SQL',
      dataSource: 'duckdb',
      sourceName: 'weekly_metrics_summary (DuckDB)',
      executionTime: 32,
    },
  },
  'compare-products': {
    id: '',
    type: 'assistant',
    content: '',
    timestamp: new Date(),
    narrative: "**Product Comparison Analysis** — Across your top product lines, Product A maintains revenue leadership but Product C shows the highest growth trajectory at **+28.4% MoM**. Recommendation: Increase inventory allocation for Product C while investigating Product B's declining margin trend.",
    chartType: 'bar',
    chartData: [
      { name: 'Product A', value: 124500, value2: 35730 },
      { name: 'Product B', value: 105200, value2: 35978 },
      { name: 'Product C', value: 89400, value2: 31290 },
      { name: 'Product D', value: 76800, value2: 23040 },
    ],
    source: {
      query: `db.products.aggregate([ { $group: { _id: "$product_name", revenue: { $sum: "$revenue" }, profit: { $sum: "$profit" } } }, { $sort: { revenue: -1 } }, { $limit: 4 } ])`,
      queryType: 'Aggregation',
      dataSource: 'mongodb',
      sourceName: 'analytics_db.products (MongoDB)',
      executionTime: 95,
    },
  },
  'revenue-drivers': {
    id: '',
    type: 'assistant',
    content: '',
    timestamp: new Date(),
    narrative: "**Revenue Driver Analysis** — The top 3 revenue drivers this quarter are:\n\n1. **Electronics** — Contributing 38% of total revenue ($189,200), with strong performance in smartphones and accessories\n2. **Home & Garden** — 24% share ($119,400), boosted by seasonal demand\n3. **Fashion** — 18% share ($89,600), driven by new collection launches\n\nKey insight: Cross-selling between Electronics and Fashion accessories increased by **15.2%**, indicating synergy potential.",
    chartType: 'bar',
    chartData: [
      { name: 'Electronics', value: 189200 },
      { name: 'Home & Garden', value: 119400 },
      { name: 'Fashion', value: 89600 },
      { name: 'Sports', value: 54300 },
      { name: 'Books', value: 32500 },
    ],
    source: {
      query: `SELECT 
  category,
  SUM(revenue) AS total_revenue,
  ROUND(SUM(revenue) * 100.0 / (SELECT SUM(revenue) FROM sales), 1) AS pct_share
FROM sales
WHERE quarter = 'Q1-2026'
GROUP BY category
ORDER BY total_revenue DESC;`,
      queryType: 'SQL',
      dataSource: 'csv',
      sourceName: 'sales_q1_2026.csv',
      executionTime: 18,
    },
  },
};
