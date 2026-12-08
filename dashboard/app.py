"""Streamlit entry point for the infrastructure control plane."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "dashboard"))

import streamlit as st

from views import render

st.set_page_config(
    page_title="UM Infrastructure Control Plane",
    page_icon="▣",
    layout="wide",
    initial_sidebar_state="expanded",
)
render()
