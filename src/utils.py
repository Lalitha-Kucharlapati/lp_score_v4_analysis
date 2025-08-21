# src/utils.py
from __future__ import annotations
import re
import os
import json
import numpy as np
import pandas as pd
from typing import List, Dict, Iterable, Tuple, Optional
from dateutil import parser as dateparser
import matplotlib.pyplot as plt

#Patterns 
POOL_RE = re.compile(r"^lp_scores\.(\d+)\.")
COMP_TOTAL_SCORE_RE = re.compile(r"^lp_scores\.(\d+)\.score_breakdown\.total_score$")
POOL_TOTAL_SCORE_RE = re.compile(r"^lp_scores\.(\d+)\.total_score$")
COMPONENT_RE = re.compile(r"^lp_scores\.(\d+)\.score_breakdown\.(.+)_score$")
CATEGORY_RE = re.compile(r"^lp_category_breakdown\.(stable-stable|stable-volatile|volatile-volatile)$")

def pool_indices_from_columns(columns: Iterable[str]) -> List[int]:
    idx = set()
    for c in columns:
        m = POOL_RE.match(c)
        if m:
            idx.add(int(m.group(1)))
    return sorted(idx)

def per_pool_total_score_columns(columns: Iterable[str]) -> Dict[int, str]:
    found = {}
    for c in columns:
        m = POOL_TOTAL_SCORE_RE.match(c)
        if m:
            found[int(m.group(1))] = c
    return found

def per_pool_breakdown_total_columns(columns: Iterable[str]) -> Dict[int, str]:
    found = {}
    for c in columns:
        m = COMP_TOTAL_SCORE_RE.match(c)
        if m:
            found[int(m.group(1))] = c
    return found

def component_columns(columns: Iterable[str]) -> Dict[int, Dict[str, str]]:
    out: Dict[int, Dict[str, str]] = {}
    for c in columns:
        m = COMPONENT_RE.match(c)
        if m:
            i = int(m.group(1))
            comp = m.group(2)
            out.setdefault(i, {})[comp] = c
    return out

def category_columns(columns: Iterable[str]) -> List[str]:
    return [c for c in columns if CATEGORY_RE.match(c)]

#  Bucketing helpers 
def decile(series: pd.Series) -> pd.Series:
    return pd.qcut(series.rank(method="first"), 10, labels=False, duplicates="drop")

def percentile(series: pd.Series, n=100) -> pd.Series:
    return pd.qcut(series.rank(method="first"), n, labels=False, duplicates="drop")

#  Plot helpers
def save_simple_lineplot(x_values, y_values, xlabel: str, ylabel: str, title: str, path: str) -> None:
    plt.figure()
    plt.plot(x_values, y_values, marker='o')
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.title(title)
    plt.tight_layout()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    plt.savefig(path)
    plt.close()

def save_simple_boxplot(series: pd.Series, title: str, path: str) -> None:
    plt.figure()
    plt.boxplot(series.dropna().values)
    plt.title(title)
    plt.tight_layout()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    plt.savefig(path)
    plt.close()

def robust_zscore(series: pd.Series) -> pd.Series:
    med = series.median()
    mad = (series - med).abs().median()
    if mad == 0:
        return pd.Series(np.zeros(len(series)), index=series.index)
    return 0.6745 * (series - med) / mad
