import os
import chromadb
from pypdf import PdfReader
from docx import Document
from core.config import CHROMA_DB_DIR


def read_file(file_path: str) -> str:
    """读取 TXT / MD / PDF / Word（含表格）文件"""
    try:
        ext = os.path.splitext(file_path)[1].lower()
        if ext in [".txt", ".md"]:
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        elif ext == ".pdf":
            reader = PdfReader(file_path)
            pages = [page.extract_text() or "" for page in reader.pages]
            return "\n".join(pages).strip()
        elif ext == ".docx":
            doc = Document(file_path)
            parts = [p.text for p in doc.paragraphs if p.text.strip()]
            for table in doc.tables:
                for row in table.rows:
                    row_text = " | ".join(cell.text.strip() for cell in row.cells)
                    if row_text.strip():
                        parts.append(row_text)
            return "\n".join(parts)
        else:
            return f"不支持的文件格式：{ext}"
    except Exception as e:
        return f"读取文件失败：{str(e)}"


def _get_bigrams(text: str) -> set:
    """提取中文 2-gram 词片，用于关键词重排"""
    clean = "".join(text.split())
    return {clean[i:i+2] for i in range(len(clean) - 1)}


def search_kb(query: str) -> str:
    """检索本地 ChromaDB 知识库（向量粗排 + 2-gram 关键词重排）"""
    try:
        chroma_client = chromadb.PersistentClient(path=CHROMA_DB_DIR)
        cols = chroma_client.list_collections()
        if not cols:
            return "知识库为空，请确认 data/chroma_db 是否已就绪。"
        col_name = cols[0] if isinstance(cols[0], str) else cols[0].name
        collection = chroma_client.get_collection(col_name)

        total = collection.count()
        if total == 0:
            return "知识库中暂无数据。"

        # 向量粗排 Top-5
        results = collection.query(query_texts=[query], n_results=min(5, total))
        docs = results["documents"][0]

        # 2-gram 关键词重排，取 Top-2
        query_bg = _get_bigrams(query)
        scored = [(len(query_bg & _get_bigrams(doc)), doc) for doc in docs]
        scored.sort(key=lambda x: x[0], reverse=True)

        top_docs = [doc for _, doc in scored[:2]]
        return "\n---\n".join(top_docs)
    except Exception as e:
        return f"知识库检索失败：{str(e)}"


# 给大模型看的工具菜单
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "读取本地指定路径的简历或 JD 文件（支持 txt/md/pdf/docx）",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {"type": "string", "description": "文件的本地路径"}
                },
                "required": ["file_path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_kb",
            "description": "查询本地内部评分标准与面试评估知识库",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "检索关键词，例如：AI Agent 实习生 评分标准"}
                },
                "required": ["query"]
            }
        }
    }
]

# 工具名 -> Python 函数映射表
TOOL_MAP = {
    "read_file": read_file,
    "search_kb": search_kb
}