from __future__ import annotations

from pathlib import Path
from typing import Optional, Tuple

import pandas as pd
import streamlit as st


DATE_COL = "日付"
START_COL = "開始時刻"
END_COL = "終了時刻"
DURATION_COL = "所要時間"
PROJECT_COL = "プロジェクト名"
SUBTASK_COL = "サブタスク名"
PLANNED_HOURS_COL = "予定時間"
PLANNED_AMOUNT_COL = "予定金額"


@st.cache_data(show_spinner="タスクデータを読み込んでいます...")
def load_task_data(csv_path: str) -> pd.DataFrame:
    """CSVを読み込み、型変換と基本前処理を行う。"""
    path = Path(csv_path)
    if not path.exists():
        st.warning(f"CSVファイルが見つかりません: `{csv_path}`")
        return pd.DataFrame()

    df = pd.read_csv(path)

    # 必須列チェック
    required_cols = [
        DATE_COL,
        START_COL,
        END_COL,
        DURATION_COL,
        PROJECT_COL,
        SUBTASK_COL,
        PLANNED_HOURS_COL,
        PLANNED_AMOUNT_COL,
    ]
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        st.error(f"必須カラムが不足しています: {', '.join(missing)}")
        return pd.DataFrame()

    # 日付・時刻の変換
    df[DATE_COL] = pd.to_datetime(df[DATE_COL], errors="coerce").dt.date
    df[START_COL] = pd.to_datetime(df[START_COL], format="%H:%M", errors="coerce").dt.time
    df[END_COL] = pd.to_datetime(df[END_COL], format="%H:%M", errors="coerce").dt.time

    # 所要時間をfloat(時間)として確保
    df[DURATION_COL] = pd.to_numeric(df[DURATION_COL], errors="coerce")

    # 予定時間・予定金額
    df[PLANNED_HOURS_COL] = pd.to_numeric(df[PLANNED_HOURS_COL], errors="coerce")
    df[PLANNED_AMOUNT_COL] = pd.to_numeric(df[PLANNED_AMOUNT_COL], errors="coerce")

    # 文字列カラム
    df[PROJECT_COL] = df[PROJECT_COL].astype(str)
    df[SUBTASK_COL] = df[SUBTASK_COL].astype(str)

    # 開始日時・終了日時の組み立て
    df["start_dt"] = pd.to_datetime(df[DATE_COL].astype(str) + " " + df[START_COL].astype(str), errors="coerce")
    df["end_dt"] = pd.to_datetime(df[DATE_COL].astype(str) + " " + df[END_COL].astype(str), errors="coerce")

    # 所要時間が欠損している場合は開始・終了から算出（時間単位）
    missing_duration = df[DURATION_COL].isna() & df["start_dt"].notna() & df["end_dt"].notna()
    df.loc[missing_duration, DURATION_COL] = (
        (df.loc[missing_duration, "end_dt"] - df.loc[missing_duration, "start_dt"]).dt.total_seconds() / 3600.0
    )

    # 補助列
    df["weekday"] = pd.to_datetime(df[DATE_COL]).dt.day_name()
    df["weekday_jp"] = pd.to_datetime(df[DATE_COL]).dt.dayofweek.map(
        {0: "月", 1: "火", 2: "水", 3: "木", 4: "金", 5: "土", 6: "日"}
    )
    df["start_hour"] = pd.to_datetime(df["start_dt"]).dt.hour

    return df.dropna(subset=[DATE_COL])


def aggregate_by_project(df: pd.DataFrame) -> pd.DataFrame:
    """プロジェクト単位で予定と実績を集計。"""
    if df.empty:
        return df

    grouped = (
        df.groupby(PROJECT_COL)
        .agg(
            total_hours=(DURATION_COL, "sum"),
            planned_hours=(PLANNED_HOURS_COL, "max"),
            planned_amount=(PLANNED_AMOUNT_COL, "first"),
            last_activity=("start_dt", "max"),
        )
        .reset_index()
    )

    grouped["progress_ratio"] = grouped["total_hours"] / grouped["planned_hours"]
    grouped["progress_ratio"] = grouped["progress_ratio"].replace([pd.NA, pd.NaT, float("inf")], 0.0)
    grouped["over_budget"] = grouped["progress_ratio"] > 1.0

    return grouped


def weekly_summary(df: pd.DataFrame) -> Tuple[float, float]:
    """今週・先週の総稼働時間（時間単位）を返す。"""
    if df.empty:
        return 0.0, 0.0

    s = pd.to_datetime(df[DATE_COL])
    week = s.dt.isocalendar().week
    year = s.dt.isocalendar().year

    latest_year = year.max()
    latest_week = week[s.dt.year == latest_year].max()

    this_week_mask = (year == latest_year) & (week == latest_week)
    last_week_mask = (year == latest_year) & (week == latest_week - 1)

    this_week_hours = df.loc[this_week_mask, DURATION_COL].sum()
    last_week_hours = df.loc[last_week_mask, DURATION_COL].sum()
    return float(this_week_hours), float(last_week_hours)


def daily_project_hours(df: pd.DataFrame) -> pd.DataFrame:
    """日別×プロジェクト別の稼働時間（スタックバー用）。"""
    if df.empty:
        return df

    pivot = (
        df.pivot_table(
            index=DATE_COL,
            columns=PROJECT_COL,
            values=DURATION_COL,
            aggfunc="sum",
            fill_value=0.0,
        )
        .sort_index()
    )
    pivot.index = pd.to_datetime(pivot.index)
    return pivot


def recent_logs(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """直近の活動ログを返す。"""
    if df.empty:
        return df
    return df.sort_values("start_dt", ascending=False).head(n)

