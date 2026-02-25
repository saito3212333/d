import streamlit as st
import plotly.express as px
import pandas as pd

from data_loader import (
    load_task_data,
    aggregate_by_project,
    DURATION_COL,
    PROJECT_COL,
)


def analysis_page() -> None:
    st.title("Self-Discipline & Time Analysis（行動分析・自己規律）")

    csv_path = st.session_state.get("csv_path", "tasks.csv")
    df = load_task_data(csv_path)

    if df.empty:
        st.info("有効なタスクデータが読み込まれていません。CSVパスやカラム構成を確認してください。")
        return

    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "集中時間帯ヒートマップ",
            "見積もり精度分析",
            "タスク細分化チェック",
            "デイリー・コンスタンス",
        ]
    )

    # 集中時間帯の特定（Heatmap）
    with tab1:
        st.subheader("集中時間帯の特定（曜日 × 時刻）")
        heat_df = df.dropna(subset=["weekday_jp", "start_hour"])
        if heat_df.empty:
            st.info("ヒートマップを描画するためのデータがありません。")
        else:
            heat_pivot = (
                heat_df.pivot_table(
                    index="weekday_jp",
                    columns="start_hour",
                    values=DURATION_COL,
                    aggfunc="sum",
                    fill_value=0.0,
                )
                .reindex(["月", "火", "水", "木", "金", "土", "日"])
                .sort_index(axis=1)
            )
            fig_heat = px.imshow(
                heat_pivot,
                labels=dict(x="開始時刻（時）", y="曜日", color="稼働時間 [h]"),
                aspect="auto",
                color_continuous_scale="Blues",
            )
            fig_heat.update_layout(height=500, margin=dict(l=10, r=10, t=40, b=10))
            st.plotly_chart(fig_heat, use_container_width=True)

    # 見積もり精度分析
    with tab2:
        st.subheader("見積もり精度分析（予定時間 vs 実績時間）")
        proj_summary = aggregate_by_project(df)
        if proj_summary.empty:
            st.info("プロジェクト集計が行えるデータがありません。")
        else:
            proj_summary = proj_summary.copy()
            proj_summary["progress_pct"] = proj_summary["progress_ratio"] * 100

            col1, col2 = st.columns([1.2, 1])

            with col1:
                fig_scatter = px.scatter(
                    proj_summary,
                    x="planned_hours",
                    y="total_hours",
                    color="over_budget",
                    color_discrete_map={True: "red", False: "steelblue"},
                    hover_data=[PROJECT_COL, "progress_pct"],
                    labels=dict(
                        planned_hours="予定時間 [h]",
                        total_hours="累計実績時間 [h]",
                    ),
                )
                max_val = max(
                    proj_summary["planned_hours"].max() or 0,
                    proj_summary["total_hours"].max() or 0,
                )
                fig_scatter.add_shape(
                    type="line",
                    x0=0,
                    y0=0,
                    x1=max_val,
                    y1=max_val,
                    line=dict(color="gray", dash="dash"),
                )
                fig_scatter.update_layout(
                    height=450,
                    margin=dict(l=10, r=10, t=40, b=10),
                )
                st.plotly_chart(fig_scatter, use_container_width=True)

            with col2:
                over_budget = proj_summary[proj_summary["over_budget"]].sort_values(
                    "progress_ratio", ascending=False
                )
                st.markdown("**予定時間を超過したプロジェクト（上位）**")
                if over_budget.empty:
                    st.info("予定時間を超過したプロジェクトはありません。")
                else:
                    top_n = st.slider("表示件数", 3, 20, 5)
                    view = over_budget.head(top_n)[
                        [PROJECT_COL, "planned_hours", "total_hours", "progress_pct"]
                    ]
                    view["progress_pct"] = view["progress_pct"].round(1)
                    st.dataframe(
                        view.rename(
                            columns={
                                PROJECT_COL: "プロジェクト",
                                "planned_hours": "予定時間[h]",
                                "total_hours": "実績時間[h]",
                                "progress_pct": "進捗率[%]",
                            }
                        ),
                        use_container_width=True,
                        hide_index=True,
                    )

    # タスク細分化チェック（Histogram）
    with tab3:
        st.subheader("タスク細分化チェック（1レコードあたりの所要時間分布）")
        duration_series = df[DURATION_COL].dropna()
        if duration_series.empty:
            st.info("ヒストグラムを描画するための所要時間データがありません。")
        else:
            fig_hist = px.histogram(
                duration_series,
                nbins=30,
                labels={DURATION_COL: "所要時間 [h]"},
            )
            fig_hist.update_layout(
                xaxis_title="1レコードあたりの所要時間 [h]",
                yaxis_title="件数",
                height=450,
                margin=dict(l=10, r=10, t=40, b=10),
            )
            st.plotly_chart(fig_hist, use_container_width=True)

            threshold = st.slider(
                "「細分化不足」とみなす閾値（1回あたりの時間）[h]",
                0.5,
                8.0,
                2.0,
                0.5,
            )
            long_tasks = df[df[DURATION_COL] >= threshold]
            st.markdown(f"**{threshold:.1f} h 以上の長時間タスク**")
            if long_tasks.empty:
                st.info("閾値を超える長時間タスクはありません。")
            else:
                cols = [
                    "日付",
                    PROJECT_COL,
                    "サブタスク名",
                    DURATION_COL,
                ]
                cols = [c for c in cols if c in long_tasks.columns]
                st.dataframe(
                    long_tasks[cols].sort_values(DURATION_COL, ascending=False),
                    use_container_width=True,
                    hide_index=True,
                )

    # デイリー・コンスタンス（Bar Chart）
    with tab4:
        st.subheader("デイリー・コンスタンス（日別総作業時間）")
        daily = (
            df.groupby("日付")[DURATION_COL]
            .sum()
            .reset_index()
            .sort_values("日付")
        )
        if daily.empty:
            st.info("日別総作業時間を表示するためのデータがありません。")
        else:
            fig_bar = px.bar(
                daily,
                x="日付",
                y=DURATION_COL,
                labels={DURATION_COL: "総作業時間 [h]", "日付": "日付"},
            )
            fig_bar.update_layout(
                height=400,
                margin=dict(l=10, r=10, t=40, b=10),
            )
            st.plotly_chart(fig_bar, use_container_width=True)

