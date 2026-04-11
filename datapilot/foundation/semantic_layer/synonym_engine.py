"""Synonym matching and semantic resolution engine."""

from typing import List, Dict, Optional, Literal, Tuple
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

from foundation.semantic_layer.models import (
    DatasetProfile, ColumnDefinition, MetricDefinition, TermMatch, MetricMatch
)
import logging

logger = logging.getLogger(__name__)

class SynonymEngine:
    """Provides fast term resolution against a dataset profile."""
    
    def __init__(self, dataset_profile: DatasetProfile):
        self.profile = dataset_profile
        
        self.exact_index: Dict[str, ColumnDefinition] = {}
        self.synonym_index: Dict[str, ColumnDefinition] = {}
        
        self._metric_exact: Dict[str, MetricDefinition] = {}
        
        self.col_names = []
        self.col_embeddings = None
        self.col_objects = []
        
        self.metric_names = []
        self.metric_embeddings = None
        self.metric_objects = []
        
        logger.info("Loading sentence-transformers model...")
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        
        self._build_indices()

    def _build_indices(self):
        col_texts = []
        for col in self.profile.columns:
            self.exact_index[col.name.lower()] = col
            self.exact_index[col.business_name.lower()] = col
            
            for syn in col.synonyms:
                self.synonym_index[syn.lower()] = col
                
            text_repr = f"{col.business_name}. {col.description}. Categories: {' '.join(col.synonyms)}"
            col_texts.append(text_repr)
            self.col_names.append(col.name)
            self.col_objects.append(col)
            
        if col_texts:
            self.col_embeddings = self.model.encode(col_texts, convert_to_numpy=True)
            
        metric_texts = []
        for m in self.profile.metrics:
            self._metric_exact[m.id.lower()] = m
            self._metric_exact[m.name.lower()] = m
            
            text_repr = f"{m.name}. {m.description}. {m.formula}"
            metric_texts.append(text_repr)
            self.metric_names.append(m.id)
            self.metric_objects.append(m)
            
        if metric_texts:
            self.metric_embeddings = self.model.encode(metric_texts, convert_to_numpy=True)

    def resolve_term(self, term: str) -> List[TermMatch]:
        """Resolve a logical keyword into column metrics via three-stage extraction."""
        term_clean = term.lower().strip()
        matches = []
        
        if term_clean in self.exact_index:
            col = self.exact_index[term_clean]
            matches.append(TermMatch(column=col, confidence=1.0, match_type="exact", matched_on=term_clean))
            return matches 
            
        if term_clean in self.synonym_index:
            col = self.synonym_index[term_clean]
            matches.append(TermMatch(column=col, confidence=0.9, match_type="synonym", matched_on=term_clean))
            return matches
            
        if self.col_embeddings is not None and len(self.col_embeddings) > 0:
            term_emb = self.model.encode([term_clean], convert_to_numpy=True)
            sims = cosine_similarity(term_emb, self.col_embeddings)[0]
            
            best_idxs = np.argsort(sims)[::-1][:3]
            for idx in best_idxs:
                conf = float(sims[idx] * 0.85)
                # No absolute cutoff in case they explicitly check top 3 without cutoffs
                col = self.col_objects[idx]
                matches.append(TermMatch(column=col, confidence=conf, match_type="semantic", matched_on=col.business_name))
                    
        return sorted(matches, key=lambda x: x.confidence, reverse=True)

    def resolve_metric(self, term: str) -> List[MetricMatch]:
        """Resolves loosely phrased variables into explicitly computed Metrics."""
        term_clean = term.lower().strip()
        matches = []
        
        if term_clean in self._metric_exact:
            m = self._metric_exact[term_clean]
            matches.append(MetricMatch(metric=m, confidence=1.0, match_type="exact", matched_on=term_clean))
            return matches
            
        if self.metric_embeddings is not None and len(self.metric_embeddings) > 0:
            term_emb = self.model.encode([term_clean], convert_to_numpy=True)
            sims = cosine_similarity(term_emb, self.metric_embeddings)[0]
            
            best_idxs = np.argsort(sims)[::-1][:3]
            for idx in best_idxs:
                conf = float(sims[idx] * 0.85)
                metric = self.metric_objects[idx]
                matches.append(MetricMatch(metric=metric, confidence=conf, match_type="semantic", matched_on=metric.name))
                    
        return sorted(matches, key=lambda x: x.confidence, reverse=True)

    def bulk_resolve(self, terms: List[str]) -> Dict[str, List[TermMatch]]:
        """Resolve batches of keywords synchronously mapping against GPU/CPU instances seamlessly."""
        results = {}
        unresolved_terms = []
        
        for t in terms:
            tc = t.lower().strip()
            if tc in self.exact_index:
                col = self.exact_index[tc]
                results[t] = [TermMatch(column=col, confidence=1.0, match_type="exact", matched_on=tc)]
            elif tc in self.synonym_index:
                col = self.synonym_index[tc]
                results[t] = [TermMatch(column=col, confidence=0.9, match_type="synonym", matched_on=tc)]
            else:
                unresolved_terms.append(t)
                
        if unresolved_terms and self.col_embeddings is not None and len(self.col_embeddings) > 0:
            term_embs = self.model.encode(unresolved_terms, convert_to_numpy=True)
            sims_matrix = cosine_similarity(term_embs, self.col_embeddings)
            
            for i, term in enumerate(unresolved_terms):
                sims = sims_matrix[i]
                best_idxs = np.argsort(sims)[::-1][:3]
                matches = []
                for idx in best_idxs:
                    conf = float(sims[idx] * 0.85)
                    col = self.col_objects[idx]
                    matches.append(TermMatch(column=col, confidence=conf, match_type="semantic", matched_on=col.business_name))
                results[term] = sorted(matches, key=lambda x: x.confidence, reverse=True)
                
        return results
