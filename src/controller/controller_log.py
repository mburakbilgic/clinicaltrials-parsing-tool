import src

from src.view.view_log import view_log


router = src.router


@router.get("/api/v2/log")
async def get_log():
    try:
        log_data = view_log()
        src.logger.info(log_data)
        return log_data
    except Exception as e:
        src.logger.error(f"Error fetching log data: {str(e)}")
        return {"error": str(e)}