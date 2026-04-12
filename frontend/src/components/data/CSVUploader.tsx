import { useState, useCallback } from 'react';
import { motion } from 'framer-motion';
import { Badge } from '@/components/ui/badge';
import { Upload, FileSpreadsheet, X, CheckCircle2 } from 'lucide-react';
import type { CSVUpload } from '@/lib/types';
import { API_BASE_URL } from '@/lib/config';

interface CSVUploaderProps {
  upload: CSVUpload;
  onChange: (csv: CSVUpload) => void;
}


export function CSVUploader({ upload, onChange }: CSVUploaderProps) {
  const [dragOver, setDragOver] = useState(false);

  const handleFile = useCallback((file: File) => {
    onChange({
      //file
      file,
      fileName: file.name,
      fileSize: file.size,
      status: 'uploading',
      uploadProgress: 0,
    });

    const uploadCSV = async () => {
      try {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('table_name', file.name.replace('.csv', '').replace(/[^a-zA-Z0-9]/g, '_'));

        const response = await fetch(`${API_BASE_URL}/dataset/upload`, {
          method: 'POST',
          body: formData
        });
        const data = await response.json();

        if (!response.ok) throw new Error(data.detail || 'Upload failed');

        onChange({
          file,
          fileName: file.name,
          fileSize: file.size,
          status: 'uploaded',
          uploadProgress: 100,
          columns: data.details?.columns || [],
          rowCount: data.details?.rows || 0,
        });
      } catch (err) {
        onChange({ file, fileName: file.name, fileSize: file.size, status: 'error', uploadProgress: 0 });
      }
    };
    uploadCSV();
  }, [onChange]);

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(false);
    const file = e.dataTransfer.files[0];
    if (file && file.name.endsWith('.csv')) {
      handleFile(file);
    }
  }, [handleFile]);

  const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) handleFile(file);
  };

  const handleRemove = () => {
    onChange({
      file: null,
      fileName: '',
      fileSize: 0,
      status: 'idle',
      uploadProgress: 0,
    });
  };

  const formatSize = (bytes: number) => {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  return (
    <div className="space-y-3">
      {/* Drop Zone */}
      {upload.status === 'idle' && (
        <label
          onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
          onDragLeave={() => setDragOver(false)}
          onDrop={handleDrop}
          className={`drop-zone flex flex-col items-center justify-center gap-2 p-6 rounded-xl cursor-pointer transition-all ${dragOver ? 'drag-over' : ''
            }`}
        >
          <div className="w-10 h-10 rounded-full bg-primary/10 flex items-center justify-center">
            <Upload className="w-5 h-5 text-primary" />
          </div>
          <div className="text-center">
            <p className="text-xs font-medium text-foreground">
              Drop CSV here or <span className="text-primary underline">browse</span>
            </p>
            <p className="text-[10px] text-muted-foreground mt-0.5">
              Supports .csv files up to 100MB
            </p>
          </div>
          <input
            type="file"
            accept=".csv"
            className="hidden"
            onChange={handleFileInput}
          />
        </label>
      )}

      {/* Upload Progress */}
      {upload.status === 'uploading' && (
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          className="p-3 rounded-lg border border-border/50 bg-muted/20 space-y-2"
        >
          <div className="flex items-center gap-2">
            <FileSpreadsheet className="w-4 h-4 text-primary" />
            <div className="flex-1 min-w-0">
              <p className="text-xs font-medium truncate">{upload.fileName}</p>
              <p className="text-[10px] text-muted-foreground">{formatSize(upload.fileSize)}</p>
            </div>
          </div>
          <div className="h-1.5 rounded-full bg-muted/50 overflow-hidden">
            <motion.div
              className="h-full rounded-full bg-gradient-to-r from-[oklch(0.50_0.22_280)] to-[oklch(0.70_0.18_200)]"
              initial={{ width: 0 }}
              animate={{ width: `${upload.uploadProgress}%` }}
              transition={{ duration: 0.3 }}
            />
          </div>
          <p className="text-[10px] text-muted-foreground text-right">
            {Math.round(upload.uploadProgress)}% processed
          </p>
        </motion.div>
      )}

      {/* Uploaded State */}
      {upload.status === 'uploaded' && (
        <motion.div
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          className="space-y-2"
        >
          <div className="flex items-center gap-2 p-2.5 rounded-lg bg-[oklch(0.65_0.17_155_/_8%)] border border-[oklch(0.65_0.17_155_/_20%)]">
            <CheckCircle2 className="w-4 h-4 text-emerald-accent" />
            <div className="flex-1 min-w-0">
              <p className="text-xs font-medium truncate">{upload.fileName}</p>
              <p className="text-[10px] text-muted-foreground">
                {formatSize(upload.fileSize)} · {upload.rowCount?.toLocaleString()} rows · {upload.columns?.length} columns
              </p>
            </div>
            <button
              onClick={handleRemove}
              className="w-5 h-5 rounded-md flex items-center justify-center hover:bg-destructive/10 transition-colors"
            >
              <X className="w-3 h-3 text-muted-foreground hover:text-destructive" />
            </button>
          </div>

          {upload.columns && (
            <div className="flex flex-wrap gap-1.5">
              {upload.columns.map((col) => (
                <Badge key={col} variant="outline" className="text-[10px] h-5 font-mono">
                  {col}
                </Badge>
              ))}
            </div>
          )}
        </motion.div>
      )}
    </div>
  );
}
