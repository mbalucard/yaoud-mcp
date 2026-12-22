"""
工具文档
    - get_tool_docs: 读取工具说明
"""

from pathlib import Path
from typing import Annotated

from yaoud_mcp.server import mcp
from pydantic import Field

from configs.general_config import FilePath

DOC_DIR = Path(FilePath.ROOT_PATH, "yaoud_mcp/erp_tools_doc")


@mcp.tool(
    name="get_tool_docs",
    title="读取工具说明",
    description="按工具名读取 Markdown 使用说明，例如 get_goods_info 详细用法先调用 get_tool_docs('get_goods_info')",
)
def get_tool_docs(
    tool_name: Annotated[str, Field(
        description="工具名", examples=["get_goods_info"])]
) -> str:
    """
    按工具名读取说明文档
    Args:
        tool_name(str): 工具名，如 get_goods_info: 也可传文档名 goods
    Returns:
        Markdown 文档内容
    """
    name_map = {
        "get_goods_info": "goods.md",
        "get_inventory_data": "inventory.md",
        "get_warehouse_info": "warehouse.md",
    }
    filename = name_map.get(tool_name, f"{tool_name}.md")
    path = DOC_DIR / filename
    if not path.is_file():
        return f"未找到工具说明：{tool_name}(期望文件 {path.name})"
    return path.read_text(encoding="utf-8")


if __name__ == "__main__":
    print(DOC_DIR)
