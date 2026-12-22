import os
from datetime import datetime
import streamlit as st
from core.config import UPLOAD_DIR
from core.agent import run_match_agent

# 1. 页面配置
st.set_page_config(page_title="JD & 简历匹配分析 Agent", layout="wide")
st.title("📄 JD & 简历智能匹配分析 Agent")
st.caption("纯 Python ReAct 引擎 + 本地 RAG（2-gram 重排优化）+ 实时轨迹直播")

# 初始化 session_state
if "report" not in st.session_state:
    st.session_state["report"] = None
if "trace_logs" not in st.session_state:
    st.session_state["trace_logs"] = []
if "report_filename" not in st.session_state:
    st.session_state["report_filename"] = "match_report.md"


def save_uploaded_file(uploaded_file):
    file_path = os.path.join(UPLOAD_DIR, uploaded_file.name)
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return file_path


# 2. 左右两栏上传区
col1, col2 = st.columns(2)

with col1:
    st.subheader("1. 上传简历")
    resume_file = st.file_uploader(
        "拖拽或点击上传简历（支持 PDF / Word / TXT）",
        type=["pdf", "docx", "txt"],
        key="resume"
    )

with col2:
    st.subheader("2. 上传岗位 JD")
    jd_file = st.file_uploader(
        "拖拽或点击上传 JD（支持 PDF / Word / TXT）",
        type=["pdf", "docx", "txt"],
        key="jd"
    )

# 3. 触发 Agent 分析
just_ran = False
if st.button("🚀 开始智能匹配", type="primary"):
    if resume_file and jd_file:
        resume_path = save_uploaded_file(resume_file)
        jd_path = save_uploaded_file(jd_file)

        with st.status("🤖 Agent 正在执行分析任务...", expanded=True) as status:
            report, trace_logs = run_match_agent(
                resume_path,
                jd_path,
                on_step=st.markdown
            )
            status.update(
                label="✅ 匹配分析完成！（点击可展开/收起执行轨迹）",
                state="complete",
                expanded=False
            )

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        st.session_state["report"] = report
        st.session_state["trace_logs"] = trace_logs
        st.session_state["report_filename"] = f"匹配分析报告_{timestamp}.md"
        just_ran = True
    else:
        st.warning("请先同时上传【简历】和【JD】两个文件哦。")

# 4. 展示分析结果与一键下载
if st.session_state["report"]:
    if not just_ran and st.session_state["trace_logs"]:
        with st.expander("🔍 查看上次分析的 Agent 工具调用轨迹"):
            for log in st.session_state["trace_logs"]:
                st.markdown(f"- {log}")

    st.divider()

    head_col, btn_col = st.columns([4, 1])
    with head_col:
        st.subheader("📊 深度匹配分析报告")
    with btn_col:
        st.download_button(
            label="📥 下载 Markdown 报告",
            data=st.session_state["report"],
            file_name=st.session_state["report_filename"],
            mime="text/markdown",
            use_container_width=True
        )

    st.markdown(st.session_state["report"])