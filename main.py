import streamlit as st

from overview import overview_page
from analysis import analysis_page


def main() -> None:
    st.set_page_config(
        page_title="Task Behavior Dashboard",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.sidebar.title("タスクログ設定")
    st.sidebar.write("分析に使用するタスクログCSVを指定してください。")

    csv_path = st.sidebar.text_input(
        "CSVファイルパス",
        value="tasks.csv",
        help="アプリと同じディレクトリ内の `tasks.csv` をデフォルトとします。",
    )

    st.session_state["csv_path"] = csv_path

    pages = {
        "Dashboard": [
            st.Page(
                overview_page,
                title="Executive Overview",
                icon="📊",
            ),
            st.Page(
                analysis_page,
                title="Self-Discipline & Time Analysis",
                icon="🧠",
            ),
        ]
    }

    navigator = st.navigation(pages)
    navigator.run()


if __name__ == "__main__":
    main()

