import src

from fastapi import HTTPException


def view_log():
    try:
        log_data = src.logger.info("Logger Started")
        return log_data
    except Exception as e:
        src.logger.error(f"Error processing log data: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))