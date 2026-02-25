import streamlit as st
import plotly.express as px
import pandas as pd

from data_loader import (
    load_task_data,
    aggregate_by_project,
    weekly_summary,
    daily_project_hours,
    recent_logs,
    DURATION_COL,
    PROJECT_COL,
    DATE_COL,
)


def overview_page() -> None:
    st.title("Executive Overview（全体俯瞰）")

    csv_path = st.session_state.get("csv_path", "tasks.csv")
    df = load_task_data(csv_path)

    if df.empty:
        st.info("有効なタスクデータが読み込まれていません。CSVパスやカラム構成を確認してください。")
        return

    proj_summary = aggregate_by_project(df)
    this_week_hours, last_week_hours = weekly_summary(df)

    col1, col2, col3 = st.columns(3)
    with col1:
        diff = this_week_hours - last_week_hours
        ratio = (this_week_hours / last_week_hours * 100) if last_week_hours > 0 else None
        st.metric(
            "今週の総稼働時間 [h]",
            f"{this_week_hours:.1f}",
            f"{diff:+.1f} h" if last_week_hours > 0 else "N/A",
        )
        if ratio is not None:
            st.caption(f"前週比: {ratio:.1f}%")

    with col2:
        active_projects = (proj_summary["total_hours"] > 0).sum()
        st.metric("アクティブなプロジェクト数", int(active_projects))

    with col3:
        over_budget_count = proj_summary["over_budget"].sum()
        st.metric("予定超過プロジェクト数", int(over_budget_count))

    st.markdown("---")

    col_left, col_right = st.columns([1.1, 1])

    # プロジェクト別・時間配分（ドーナツチャート）
    with col_left:
        st.subheader("プロジェクト別・時間配分")
        donut_source = proj_summary[proj_summary["total_hours"] > 0]
        if not donut_source.empty:
            fig_donut = px.pie(
                donut_source,
                names=PROJECT_COL,
                values="total_hours",
                hole=0.5,
                color=PROJECT_COL,
            )
            fig_donut.update_traces(textposition="inside", textinfo="percent+label")
            fig_donut.update_layout(height=400, margin=dict(l=10, r=10, t=40, b=10))
            st.plotly_chart(fig_donut, use_container_width=True)
        else:
            st.info("プロジェクト別の時間配分を表示するためのデータがありません。")

    # 日別稼働推移（スタックドバー）
    with col_right:
        st.subheader("日別稼働推移（プロジェクト別）")
        pivot = daily_project_hours(df)
        if not pivot.empty:
            stacked_df = pivot.reset_index().melt(
                id_vars=[DATE_COL],
                var_name=PROJECT_COL,
                value_name=DURATION_COL,
            )
            fig_stack = px.bar(
                stacked_df,
                x=DATE_COL,
                y=DURATION_COL,
                color=PROJECT_COL,
                hover_data=[PROJECT_COL, DURATION_COL],
            )
            fig_stack.update_layout(
                barmode="stack",
                height=400,
                margin=dict(l=10, r=10, t=40, b=10),
            )
            st.plotly_chart(fig_stack, use_container_width=True)
        else:
            st.info("日別稼働推移を表示するためのデータがありません。")

    st.markdown("---")

    # 直近の活動ログ
    st.subheader("直近の活動ログ")
    logs = recent_logs(df, n=10)
    if logs.empty:
        st.info("表示可能なログがありません。")
    else:
        display_cols = [
            DATE_COL,
            PROJECT_COL,
            "サブタスク名",
            DURATION_COL,
            "start_dt",
            "end_dt",
        ]
        display_cols = [c for c in display_cols if c in logs.columns]
        st.dataframe(
            logs[display_cols],
            use_container_width=True,
            hide_index=True,
        )

