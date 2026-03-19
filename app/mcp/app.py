from fastmcp import FastMCP

def registerExtras(mcp: FastMCP) -> FastMCP:
    
    @mcp.tool(name="funcExtra")
    def funcExtra(input_data):
        return f"Resultado de funcExtra con input: {input_data}"

    @mcp.tool()
    def complejo(a: int, b: int) -> int:
        """Realiza un calculo complejo de dos números enteros."""
        return a + b
    
    @mcp.resource(uri = "resource://recursoExtra", name="recursoExtra")
    def recursoExtra():
        return {"message": "Este es un recurso extra"}


    return mcp

