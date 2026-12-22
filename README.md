# 📄 JD & 简历智能匹配分析 Agent

一个基于 **纯 Python 手写 ReAct 引擎 + 本地 RAG 知识库 + Streamlit 交互前端** 构建的智能求职辅助 Agent。支持拖拽上传 PDF / Word / TXT 格式的简历与岗位 JD，自主读取文档、检索内部评分标准，并输出带打分与追问建议的深度匹配报告。

## ✨ 核心特性

- **纯 Python 手写 ReAct 引擎**：不依赖 LangChain/LangGraph 等黑盒框架，自主实现 `while` 循环调度、`max_steps` 防死循环、多工具并行调用及 `try/except` 工具报错自愈机制。
- **多格式文档深度解析**：支持 TXT、Markdown、PDF（含空白页兜底）及 Word（支持段落与 `doc.tables` 表格内容完整提取）。
- **本地 RAG 与中文检索调优**：基于 ChromaDB 持久化存储内部评分标准，采用 **“向量粗排（Top-5）+ 中文 2-gram 关键词重排（Top-2）”** 混合检索策略，解决默认英文 Embedding 模型中文搜偏问题，测试集 Top-1 命中率从 **33% 提升至 100%**。
- **可视化交互与实时轨迹直播**：基于 Streamlit 搭建 Web 界面，支持实时展示 Agent 思考与工具调用过程（`st.status`），结合 `session_state` 实现报告状态持久化与一键导出 Markdown。

## 🏗️ 系统架构

```mermaid
flowchart LR
    A[Streamlit 网页前端<br/>上传简历 & JD] --> B[ReAct Agent 调度引擎<br/>core/agent.py]
    B -->|并行调用| C[文档解析工具<br/>read_file: PDF/Word/TXT]
    B -->|查询评分标准| D[本地 RAG 检索工具<br/>search_kb: 向量粗排 + 2-gram 重排]
    D --> E[(ChromaDB 向量库<br/>data/chroma_db)]
    C --> B
    D --> B
    B -->|实时回调 on_step| A
    B -->|输出 Markdown 报告| A