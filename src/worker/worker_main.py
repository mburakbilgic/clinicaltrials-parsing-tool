import src


import requests
from fastapi import HTTPException

from src.model.response_base import ResponseClinicalTrial as ResBody



class Worker:


    def __init__(self):
        self.response = requests.get(src.api_url, params=src.params)
        self.nextPageToken = None


    def func_get_clinicaltrials(self, nct_id=None):
        try:
            all_studies = []
            while True:
                if self.response.status_code == 200:
                    data = self.response.json()
                    studies = data["studies"]
                    all_studies.extend(studies)
                    nextPageToken = data.get("nextPageToken")
                    src.logger.debug(
                        f"page_token: {nextPageToken}\t"
                          f"all_studies: {len(all_studies)}"
                    )
                    if nextPageToken is not None:
                        src.params["pageToken"] = nextPageToken
                        self.response = requests.get(src.api_url, params=src.params)
                        data = self.response.json()
                        studies = data["studies"]
                        all_studies.extend(studies)
                    else:
                        break
                else:
                    raise HTTPException(status_code=500, detail="Error fetching clinical trials data")
            if nct_id:
                studies = [study for study in all_studies if study["protocolSection"]["identificationModule"]["nctId"] == nct_id]
                return studies
            return all_studies
        except Exception as e:
            src.logger.error(f"Error fetching clinical trials data: {str(e)}")
            raise HTTPException(status_code=500, detail=str(e))


    @staticmethod
    def _parse_date(date_str: str) -> src.datetime | None:
        if not date_str:
            return None
        try:
            return src.datetime.strptime(date_str, "%Y-%m-%d")
        except Exception:
            return None


    def func_fillna_studies(self, sections):
        try:
            keys_to_check = [
                ("identificationModule", "nctId"),
                ("identificationModule", "briefTitle"),
                ("identificationModule", "officialTitle"),
                ("statusModule", "statusVerifiedDate"),
                ("statusModule", "overallStatus"),
                ("statusModule", "overallStatus"),
                ("statusModule", "overallStatus"),
                ("descriptionModule", "briefSummary"),
                ("descriptionModule", "detailedDescription"),
                ("conditionsModule", "conditions"),
                ("designModule", "studyType"),
                ("eligibilityModule", "eligibilityCriteria")
            ]

            for key, subkey in keys_to_check:
                if key in sections and subkey in sections[key]:
                    continue
                else:
                    sections[key] = sections.get(key, {})
                    sections[key][subkey] = "N_A"

            return sections
        except Exception as e:
            src.logger.error(f"Error filling in missing values: {str(e)}")
            raise HTTPException(status_code=500, detail=str(e))


    def func_mapping_clinicaltrials(self):
        try:
            studies = self.func_get_clinicaltrials()

            clinical_trials = []

            for each in range(len(studies)):
                section = studies[each]["protocolSection"]

                self.func_fillna_studies(section)

                identificationModule = section["identificationModule"]
                statusModule = section["statusModule"]
                descriptionModule = section["descriptionModule"]
                conditionsModule = section["conditionsModule"]
                designModule = section["designModule"]
                eligibilityModule = section["eligibilityModule"]
                lastUpdatePostDateStruct = statusModule["lastUpdatePostDateStruct"]
                response = ResBody(
                    nct_id=identificationModule["nctId"],
                    brief_title=identificationModule["briefTitle"],
                    official_title=identificationModule["officialTitle"],
                    status_verified_date=statusModule["statusVerifiedDate"],
                    overall_status=statusModule["overallStatus"],
                    last_update_date = lastUpdatePostDateStruct["date"],
                    last_update_type = lastUpdatePostDateStruct["type"],
                    brief_summary=descriptionModule["briefSummary"],
                    detailed_description=descriptionModule["detailedDescription"],
                    conditions=conditionsModule["conditions"],
                    study_type=designModule["studyType"],
                    eligibility_criteria=eligibilityModule["eligibilityCriteria"]
                )

                clinical_trials.append({
                    "nct_id": response.nct_id,
                    "brief_title": response.brief_title,
                    "official_title": response.official_title,
                    "status_verified_date": response.status_verified_date,
                    "overall_status": response.overall_status,
                    "last_update_date": response.last_update_date,
                    "last_update_type": response.last_update_type,
                    "brief_summary": response.brief_summary,
                    "detailed_description": response.detailed_description,
                    "conditions": response.conditions,
                    "study_type": response.study_type,
                    "eligibility_criteria": response.eligibility_criteria
                })

            return clinical_trials
        except Exception as e:
            src.logger.error(f"Error mapping clinical trials data: {str(e)}")
            raise HTTPException(status_code=500, detail=str(e))

    def func_update_db(self):
        try:
            clinical_trials = self.func_mapping_clinicaltrials()
        except Exception as e:
            src.logger.error(f"[UPDATE] Error fetching mapping data: {str(e)}")
            raise

        inserted = 0
        updated = 0
        skipped = 0
        missing_dates = 0
        deleted = 0

        current_nct_ids = set()

        for trial in clinical_trials:
            try:
                nct_id = trial.get("nct_id")
                if not nct_id:
                    src.logger.debug("[UPDATE] Study skipped: missing nct_id")
                    skipped += 1
                    continue

                overall_status = trial.get("overall_status")
                if overall_status != "RECRUITING":
                    src.logger.debug(
                        f"[UPDATE] {nct_id} skipped: overall_status={overall_status}"
                    )
                    skipped += 1
                    continue

                current_nct_ids.add(nct_id)

                new_last_date_str = trial.get("last_update_date")
                new_last_date = self._parse_date(new_last_date_str)

                if not new_last_date:
                    src.logger.debug(
                        f"[UPDATE] {nct_id} skipped: invalid or missing last_update_date in new data"
                    )
                    missing_dates += 1
                    continue

                existing = src.collection.find_one({"nct_id": nct_id})

                if existing is None:
                    src.collection.insert_one(trial)
                    inserted += 1
                    src.logger.debug(
                        f"[INSERT] {nct_id} inserted with last_update_date={new_last_date_str}"
                    )
                    continue

                existing_last_date_str = existing.get("last_update_date")
                existing_last_date = self._parse_date(existing_last_date_str)

                if not existing_last_date:
                    src.collection.replace_one({"_id": existing["_id"]}, trial)
                    updated += 1
                    src.logger.debug(
                        f"[UPDATE] {nct_id} updated (existing had no valid last_update_date)"
                    )
                    continue

                if new_last_date > existing_last_date:
                    src.collection.replace_one({"_id": existing["_id"]}, trial)
                    updated += 1
                    src.logger.debug(
                        f"[UPDATE] {nct_id} updated: "
                        f"{existing_last_date_str} -> {new_last_date_str}"
                    )
                else:
                    skipped += 1
                    src.logger.debug(
                        f"[SKIP] {nct_id} not updated: "
                        f"existing={existing_last_date_str}, new={new_last_date_str}"
                    )

            except Exception as e_study:
                src.logger.error(f"[UPDATE] Error processing study: {str(e_study)}")

        try:
            delete_filter = {
                "overall_status": "RECRUITING",
                "nct_id": {"$nin": list(current_nct_ids)},
            }
            delete_result = src.collection.delete_many(delete_filter)
            deleted = delete_result.deleted_count

            src.logger.info(
                f"[DELETE] Removed {deleted} recruiting trials not present in latest API response"
            )
        except Exception as e_del:
            src.logger.error(f"[DELETE] Error while deleting outdated trials: {str(e_del)}")

        summary = {
            "inserted": inserted,
            "updated": updated,
            "skipped": skipped,
            "missing_dates": missing_dates,
            "deleted": deleted,
            "total_fetched": len(clinical_trials),
            "current_nct_ids_count": len(current_nct_ids),
        }

        src.logger.info(f"[UPDATE] Finished updating clinical_trials: {summary}")
        return summary


    def func_post_db(self):
        try:
            data = self.func_mapping_clinicaltrials()

            src.collection.insert_many(data)

            return {"status": "success"}
        except Exception as e:
            src.logger.error(f"Error posting clinical trials data to MongoDB: {str(e)}")
            raise HTTPException(status_code=500, detail=str(e))
