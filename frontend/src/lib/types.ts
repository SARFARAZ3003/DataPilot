// ===== Data Source Types =====
export type DataSourceType = 'database' | 'csv';

export interface DatabaseConnection {
  uri: string;
  status: 'disconnected' | 'connecting' | 'connected' | 'error';
  database?: string;
  tables?: string[];
  columns?: string[];
}

export interface CSVUpload {
  file: File | null;
  fileName: string;
  fileSize: number;
  status: 'idle' | 'uploading' | 'uploaded' | 'error';
  columns?: string[];
  rowCount?: number;
  uploadProgress: number;
}

export interface DataSource {
  type: DataSourceType;
  database: DatabaseConnection;
  csv: CSVUpload;
}

// ===== Metric Types =====
export interface DerivedMetric {
  id: string;
  name: string;
  formula: string;
  columns: string[];
  isValid: boolean;
}

// ===== Chat Types =====
export interface ChartDataPoint {
  name: string;
  value: number;
  value2?: number;
  category?: string;
}

export interface TableColumn {
  key: string;
  label: string;
}

export interface TableData {
  columns: TableColumn[];
  rows: Record<string, string | number>[];
}

export interface SourceInfo {
  query: string;
  queryType: 'SQL' | 'NoSQL' | 'Aggregation';
  dataSource: DataSourceType;
  sourceName: string;
  executionTime: number; // ms
}

export interface ChatMessage {
  id: string;
  type: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  // Assistant-only fields
  narrative?: string;
  chartData?: ChartDataPoint[];
  chartType?: 'bar' | 'line' | 'area' | 'pie' | 'donut' | string;
  tableData?: TableData;
  source?: SourceInfo;
}

// ===== Theme =====
export type ChartType = 'line' | 'bar' | 'area';
export type MetricRole = 'measure' | 'dimension' | 'datetime';
export type Theme = 'dark' | 'light';
export type QueryMode = 'normal' | 'extended';
