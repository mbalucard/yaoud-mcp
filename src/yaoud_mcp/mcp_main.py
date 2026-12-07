from yaoud_mcp.server import mcp
from yaoud_mcp.mcp_tools import *
from typing import Literal


Transport = Literal["stdio", "sse", "streamable-http"]


def main(
    transport:Transport = "streamable-http"
) -> None:
    try:
        mcp.run(transport=transport)
    except KeyboardInterrupt:
        pass

if __name__ == "__main__":
    # 也可 "stdio" / "sse" / "streamable-http"
    main()
