from .lab_support import initialize
from .schemas import CompareIn, CompareOut, ErrorOut, RunOut


MCP_TOOLS = []


def register(app, database, compare_handler, feature_tools):
    @app.post("/runtime", response_model=RunOut, responses={503: {"model": ErrorOut}})
    async def runtime(request: CompareIn):
        """Return the actual observation-driven event ledger, not a reconstructed animation."""
        database().snapshot()
        report = CompareOut.model_validate(await compare_handler(request))
        return next(row for row in report.results if row.candidate == "observation-driven")
