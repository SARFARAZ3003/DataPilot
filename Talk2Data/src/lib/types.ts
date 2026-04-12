// ===== Data Source Types =====
export type DataSourceType = 'mongodb' | 'duckdb' | 'csv';

export interface MongoDBConnection {
  uri: string;
  status: 'disconnected' | 'connecting' | 'connected' | 'error';
  database?: string;
  collections?: string[];
}

export interface DuckDBConnection {
  mode: 'local' | 'wasm';
  status: 'disconnected' | 'connecting' | 'connected' | 'error';
  filePath?: string;
  tables?: string[];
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
  mongodb: MongoDBConnection;
  duckdb: DuckDBConnection;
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
  chartType?: 'bar' | 'line' | 'area';
  tableData?: TableData;
  source?: SourceInfo;
}

// ===== Theme =====
export type Theme = 'light' | 'dark';
