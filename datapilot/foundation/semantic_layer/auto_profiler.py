"""Automatic dataset profiling."""

import re
import math
from typing import Optional, List, Tuple
import pandas as pd
import datetime

from foundation.connectors.base_connector import DataConnector
from foundation.semantic_layer.models import (
    DatasetProfile, ColumnDefinition, MetricDefinition
)
import logging

logger = logging.getLogger(__name__)

class AutoProfiler:
    """Analyzes a dataset to automatically produce a DatasetProfile (semantic layer)."""
    
    def __init__(self):
        # We define synonym mappings here logically or cluster dictionary.
        self._synonym_clusters = {
            "revenue": ["sales", "income", "earnings", "top line", "gross"],
            "region": ["area", "territory", "geography", "location", "zone"],
            "product": ["item", "sku", "offering", "commodity", "good"],
            "cost": ["expense", "expenditure", "outgoings", "cogs"],
            "customer": ["client", "buyer", "user", "purchaser"],
            "date": ["day", "time", "period", "timestamp", "dt"],
            "amount": ["amt", "value", "total", "sum", "quantity"]
        }

    def profile(self, connector: DataConnector, table_name: str) -> DatasetProfile:
        """Main entry point to profile an entire table inside a connector."""
        row_count = connector.get_row_count(table_name)
        
        sample_size = min(10000, row_count) if row_count > 0 else 1000
        df_sample = connector.get_sample(table_name, n=sample_size)
        
        columns = []
        for col_name in df_sample.columns:
            series = df_sample[col_name]
            
            type_class = self.classify_column_type(series)
            business_name = self.humanize_column_name(col_name)
            desc = self.infer_description(col_name, series)
            unit = self.infer_unit(col_name, series)
            agg = self.infer_aggregation(type_class, col_name)
            is_dim, is_meas = self.classify_role(type_class, series)
            syns = self.generate_synonyms(col_name, business_name)
            is_pii = self.detect_pii(col_name, series)
            
            total_cells = len(series)
            total_nulls = series.isna().sum()
            comp = 1.0 - (total_nulls / total_cells) if total_cells > 0 else 0.0
            
            col_def = ColumnDefinition(
                name=col_name,
                business_name=business_name,
                type_class=type_class,
                is_dimension=is_dim,
                is_measure=is_meas,
                description=desc,
                unit=unit,
                aggregation_default=agg,
                synonyms=syns,
                is_pii=is_pii,
                completeness=float(comp)
            )
            columns.append(col_def)

        primary_date = self._find_primary_date(columns)
        
        completeness_overall = sum(c.completeness for c in columns) / len(columns) if columns else 1.0
        consistency = 1.0 
        
        freshness = 1.0
        if primary_date and not df_sample[primary_date.name].empty:
            date_series = pd.to_datetime(df_sample[primary_date.name], errors='coerce').dropna()
            if not date_series.empty:
                max_dt = date_series.max()
                if isinstance(max_dt, pd.Timestamp):
                    days_diff = (pd.Timestamp.now() - max_dt).days
                    if days_diff <= 7:
                        freshness = 1.0
                    else:
                        freshness = max(0.0, 1.0 - (days_diff / 365.0))
                        
        uniqueness = 1.0
        if not df_sample.empty:
            num_dupes = df_sample.duplicated().sum()
            uniqueness = 1.0 - (num_dupes / len(df_sample))
            
        data_quality_score = (completeness_overall + consistency + freshness + uniqueness) / 4.0
        
        metrics = self.detect_metrics(columns)
        
        return DatasetProfile(
            table_name=table_name,
            row_count=row_count,
            primary_date_column=primary_date.name if primary_date else None,
            data_quality_score=data_quality_score,
            completeness=completeness_overall,
            consistency=consistency,
            freshness=freshness,
            uniqueness=uniqueness,
            columns=columns,
            metrics=metrics
        )

    def classify_column_type(self, series: pd.Series) -> str:
        if series.empty:
            return "unknown"
            
        series_clean = series.dropna()
        if series_clean.empty:
            return "unknown"
            
        if series_clean.nunique() == 2:
            uv = set(series_clean.astype(str).str.lower())
            bool_sets = [{"true", "false"}, {"t", "f"}, {"y", "n"}, {"yes", "no"}, {"0", "1"}, {"0.0", "1.0"}]
            if uv in bool_sets:
                return "boolean"
                
        if pd.api.types.is_numeric_dtype(series):
            return "numeric"
            
        if pd.api.types.is_datetime64_any_dtype(series):
            return "datetime"
            
        if pd.api.types.is_object_dtype(series) or pd.api.types.is_string_dtype(series):
            # Optimistically parse numerics
            num_parsed = pd.to_numeric(series_clean, errors='coerce')
            if num_parsed.notna().mean() > 0.8:
                return "numeric"
                
            dt_parsed = pd.to_datetime(series_clean, errors='coerce', format='mixed')
            if dt_parsed.notna().mean() > 0.8:
                return "datetime"
            
            unique_count = series_clean.nunique()
            rto = unique_count / len(series_clean)
            if unique_count < 50 or rto < 0.05:
                return "categorical"
                
            avg_len = series_clean.astype(str).str.len().mean()
            if avg_len > 50:
                return "text"
                
            return "categorical"
            
        return "unknown"

    def humanize_column_name(self, col: str) -> str:
        mapping = {
            "rev": "Revenue", "amt": "Amount", "qty": "Quantity",
            "dt": "Date", "cnt": "Count", "avg": "Average",
            "num": "Number", "pct": "Percentage", "desc": "Description",
            "cat": "Category", "yr": "Year", "mo": "Month",
            "wk": "Week", "cust": "Customer", "prod": "Product",
            "txn": "Transaction", "id": "ID", "addr": "Address",
            "tel": "Telephone", "mgr": "Manager"
        }
        
        parts = re.sub(r'([a-z])([A-Z])', r'\1 \2', col)
        parts = parts.replace("_", " ").replace("-", " ")
        words = parts.lower().split()
        
        humanized = []
        for w in words:
            if w in mapping:
                humanized.append(mapping[w])
            else:
                humanized.append(w.capitalize())
                
        if len(humanized) == 2 and humanized[0] in ["Revenue", "Amount", "Quantity", "Count", "Average"] and humanized[1] in ["Net", "Gross", "Total", "Avg", "Min", "Max", "Value"]:
            humanized = [humanized[1], humanized[0]]
                
        return " ".join(humanized)

    def infer_description(self, col: str, series: pd.Series) -> str:
        s = series.dropna()
        if s.empty:
            return f"Empty or fully null data series for {col}."
            
        if pd.api.types.is_numeric_dtype(s):
            min_val, max_val = s.min(), s.max()
            med_val = s.median()
            return f"Numeric measure representing {col} values, ranging from {min_val:,.2f} to {max_val:,.2f} with a median of {med_val:,.2f}."
        elif pd.api.types.is_datetime64_any_dtype(s):
            return f"Datetime series for {col} ranging from {s.min()} to {s.max()}."
        else:
            uv = s.nunique()
            return f"String/Categorical attribute representing {col} containing {uv} unique distinct values."

    def infer_unit(self, col: str, series: pd.Series) -> Optional[str]:
        name_lower = col.lower()
        if any(w in name_lower for w in ["revenue", "cost", "price", "amount", "spend"]):
            return "USD"
        if any(w in name_lower for w in ["rate", "pct", "percent"]):
            return "percentage"
        if any(w in name_lower for w in ["count", "qty", "quantity", "units"]):
            return "units"
        if "days" in name_lower: return "days"
        if "hours" in name_lower: return "hours"
        if "minutes" in name_lower: return "minutes"
        
        if pd.api.types.is_numeric_dtype(series):
            s = series.dropna()
            if not s.empty:
                max_v = s.max()
                min_v = s.min()
                if min_v >= 0 and max_v <= 1.0:
                    return "ratio"
                if min_v >= 0 and max_v <= 100.0:
                    return "percentage"
        return None

    def infer_aggregation(self, col_type: str, col_name: str) -> str:
        name_lower = col_name.lower()
        if col_type == "numeric":
            if any(w in name_lower for w in ["rate", "pct", "percent", "avg"]):
                return "AVG"
            if any(w in name_lower for w in ["id", "code"]):
                return "COUNT_DISTINCT"
            return "SUM"
        elif col_type == "datetime":
            return "MAX"
        return "COUNT"

    def classify_role(self, col_type: str, series: pd.Series) -> Tuple[bool, bool]:
        if col_type in ["categorical", "boolean", "text", "datetime"]:
            return True, False
            
        unique_cnt = series.nunique()
        if unique_cnt < 20: 
            return True, True
            
        return False, True 

    def generate_synonyms(self, col_name: str, business_name: str) -> List[str]:
        synonyms = [business_name.lower(), col_name.lower()]
        parts = business_name.lower().split()
        
        for part in parts:
            if part in self._synonym_clusters:
                synonyms.extend(self._synonym_clusters[part])
                
        syns = list(set(synonyms))
        return syns

    def detect_pii(self, col_name: str, series: pd.Series) -> bool:
        name_l = col_name.lower()
        if any(w in name_l for w in ["email", "phone", "ssn", "social", "dob", "birth", "salary"]):
            if "product_name" not in name_l:
                return True
                
        s = series.dropna().astype(str)
        if s.empty:
            return False
            
        r_email = r'\b[\w.+-]+@[\w-]+\.[\w.]+\b'
        r_phone = r'\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b'
        r_ssn = r'\b\d{3}-\d{2}-\d{4}\b'
        
        count = len(s)
        if s.str.contains(r_email, regex=True).sum() / count > 0.05: return True
        if s.str.contains(r_phone, regex=True).sum() / count > 0.05: return True
        if s.str.contains(r_ssn, regex=True).sum() / count > 0.05: return True
        
        if s.str.contains(r'(?<!\.)\b\d{13,19}\b(?!\.)', regex=True).sum() / count > 0.05: return True
            
        return False

    def _find_primary_date(self, columns: List[ColumnDefinition]) -> Optional[ColumnDefinition]:
        date_cols = [c for c in columns if c.type_class == "datetime"]
        if not date_cols:
            return None
        if len(date_cols) == 1:
            return date_cols[0]
            
        for c in date_cols:
            n = c.name.lower()
            if any(w in n for w in ["date", "time", "created", "timestamp"]):
                return c
        return date_cols[0]

    def detect_metrics(self, columns: List[ColumnDefinition]) -> List[MetricDefinition]:
        metrics = []
        names_dict = {c.name.lower(): c for c in columns}
        
        def push_metric(m_id, name, desc, formula):
            metrics.append(MetricDefinition(id=m_id, name=name, description=desc, formula=formula))
            
        rev_col = None
        for k in names_dict.keys():
            if "revenue" in k or "sales" in k:
                rev_col = names_dict[k].name
                break
                
        cost_col = None
        for k in names_dict.keys():
            if k == "cost" or "expense" in k:
                cost_col = names_dict[k].name
                break
                
        unit_col = None
        for k in names_dict.keys():
            if "unit" in k or "qty" in k or "quantity" in k:
                unit_col = names_dict[k].name
                break
                
        if rev_col:
            push_metric(
                f"total_{rev_col}", "Total Revenue", f"Total aggregated {rev_col}", f"SUM({rev_col})"
            )
            push_metric(
                f"avg_{rev_col}", "Average Revenue", f"Average size per line-item", f"AVG({rev_col})"
            )
            push_metric(
                f"revenue_growth", "Revenue Growth", "Percentage growth", f"(SUM({rev_col}) - LAG(SUM({rev_col})))/LAG(SUM({rev_col}))*100"
            )
            
        if rev_col and cost_col:
            push_metric("profit", "Profit", "Revenue minus cost", f"SUM({rev_col} - {cost_col})")
            push_metric("profit_margin", "Profit Margin", "Percentage of profit", f"SUM({rev_col} - {cost_col}) / SUM({rev_col}) * 100")
            
        if unit_col:
            push_metric(f"total_{unit_col}", "Total Units", "Total volume counts", f"SUM({unit_col})")
            push_metric("avg_order_size", "Average Order Size", "Mean unit count per row", f"AVG({unit_col})")
            
        if rev_col and unit_col:
            push_metric("asp", "Average Selling Price", "Price per unit volume", f"SUM({rev_col}) / SUM({unit_col})")
            
        if not metrics:
            for c in columns:
                if c.is_measure and c.aggregation_default == "SUM":
                    push_metric(f"total_{c.name}", f"Total {c.business_name}", "Summation basic.", f"SUM({c.name})")
                elif c.type_class in ("categorical", "boolean"):
                    push_metric(f"count_{c.name}", f"Total {c.business_name} Count", "Counts of distinct records.", f"COUNT_DISTINCT({c.name})")
                    
        if len(metrics) < 3 and columns:
            metrics.append(MetricDefinition(id="row_count", name="Total Rows", description="Count of all rows", formula="COUNT(*)"))
            if len(metrics) < 3:
                numeric_cols = [c for c in columns if c.type_class == "numeric"]
                for nc in numeric_cols:
                    metrics.append(MetricDefinition(id=f"max_{nc.name}", name=f"Max {nc.business_name}", description="Highest volume recorded", formula=f"MAX({nc.name})"))
                    if len(metrics) >= 3:
                        break
                        
        return metrics
