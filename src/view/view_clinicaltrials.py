import src

from fastapi import HTTPException

from src.model.request_base import RequestStudiesClinicalTrial

def request_studies(data: RequestStudiesClinicalTrial):
    try:
        return data
    except Exception as e:
        src.logger.error(f"Error processing request data: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


def response_studies(data: dict):
    try:
        return data
    except Exception as e:
        src.logger.error(f"Error processing response data: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))