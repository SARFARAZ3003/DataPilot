import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { MongoDBConnector } from './MongoDBConnector';
import { DuckDBConnector } from './DuckDBConnector';
import { CSVUploader } from './CSVUploader';
import { Database, HardDrive, FileSpreadsheet } from 'lucide-react';
import type { DataSource, DataSourceType } from '@/lib/types';

interface DataConnectivityHubProps {
  dataSource: DataSource;
  onDataSourceChange: (ds: DataSource) => void;
}

export function DataConnectivityHub({ dataSource, onDataSourceChange }: DataConnectivityHubProps) {
  const handleTabChange = (value: string) => {
    onDataSourceChange({ ...dataSource, type: value as DataSourceType });
  };

  return (
    <div className="space-y-3">
      <p className="text-xs text-muted-foreground px-1">
        Connect to your data source to start querying.
      </p>

      <Tabs value={dataSource.type} onValueChange={handleTabChange} className="w-full">
        <TabsList className="w-full grid grid-cols-3 h-9 bg-muted/50">
          <TabsTrigger value="mongodb" className="text-xs gap-1 data-[state=active]:bg-card data-[state=active]:shadow-sm">
            <Database className="w-3 h-3" />
            <span className="hidden sm:inline">Mongo</span>
          </TabsTrigger>
          <TabsTrigger value="duckdb" className="text-xs gap-1 data-[state=active]:bg-card data-[state=active]:shadow-sm">
            <HardDrive className="w-3 h-3" />
            <span className="hidden sm:inline">DuckDB</span>
          </TabsTrigger>
          <TabsTrigger value="csv" className="text-xs gap-1 data-[state=active]:bg-card data-[state=active]:shadow-sm">
            <FileSpreadsheet className="w-3 h-3" />
            <span className="hidden sm:inline">CSV</span>
          </TabsTrigger>
        </TabsList>

        <TabsContent value="mongodb" className="mt-3">
          <MongoDBConnector
            connection={dataSource.mongodb}
            onChange={(mongodb) => onDataSourceChange({ ...dataSource, mongodb })}
          />
        </TabsContent>

        <TabsContent value="duckdb" className="mt-3">
          <DuckDBConnector
            connection={dataSource.duckdb}
            onChange={(duckdb) => onDataSourceChange({ ...dataSource, duckdb })}
          />
        </TabsContent>

        <TabsContent value="csv" className="mt-3">
          <CSVUploader
            upload={dataSource.csv}
            onChange={(csv) => onDataSourceChange({ ...dataSource, csv })}
          />
        </TabsContent>
      </Tabs>
    </div>
  );
}
