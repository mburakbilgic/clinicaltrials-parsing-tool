import src
from src.worker.worker_main import Worker
from src.view.view_clinicaltrials import response_studies


router = src.router


@router.put("/api/v2/update_studies")
async def update_studies():
    try:
        summary = Worker().func_update_db()
        return {
            "status": "ok",
            "summary": summary,
        }
    except Exception as e:
        src.logger.error(f"Error updating clinical trials data: {str(e)}")
        return {"error": str(e)}


@router.post("/api/v2/post_studies")
async def post_studies():
    try:
        mapped_studies = Worker().func_post_db()
        return response_studies(mapped_studies)
    except Exception as e:
        src.logger.error(f"Error posting clinical trials data: {str(e)}")
        return {"error": str(e)}
