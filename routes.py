# -*- coding: utf-8 -*-
import json
import logging

from flask import Blueprint, abort
from flask import current_app as app
from flask import request
from werkzeug.datastructures import MultiDict
from werkzeug.exceptions import HTTPException

logger = logging.getLogger("[API]")

routes_bp = Blueprint("routes", __name__)

# All required. Order matters: the first missing one is reported.
PARAMS = ("channel_url", "mfrom", "send_uid", "subject", "subscribers", "text")
LIST_PARAMS = ("subscribers",)
MISSING_MESSAGE = (
    "Missing required parameter in the JSON body or the post body or the query string"
)


def to_str(value):
    return None if value is None else str(value)


def get_request_values():
    """
    Collect the parameters from the JSON body, the form and the query string.
    """
    values = MultiDict()
    if request.is_json:
        data = request.get_json()  # malformed JSON: 400
        if not isinstance(data, dict):
            abort(400, "The JSON body must be an object.")
        values.update(data)  # lists become multiple values
    values.update(request.values)
    return values


@routes_bp.post("/add-to-queue")
def add_to_queue():
    values = get_request_values()
    for name in PARAMS:
        if name not in values:
            return {"message": {name: MISSING_MESSAGE}}, 400
    unknown = [name for name in values if name not in PARAMS]
    if unknown:
        return {"message": "Unknown arguments: {}".format(", ".join(unknown))}, 400

    params = {
        name: (
            [to_str(v) for v in values.getlist(name)]
            if name in LIST_PARAMS
            else to_str(values.get(name))
        )
        for name in PARAMS
    }
    files = request.files
    if files:
        params["attachments"] = [
            {
                "content_type": v.content_type,
                "filename": k,
                "data": v.read(),
            }
            for k, v in files.items()
        ]
    logger.info("")
    logger.info("#######################")
    logger.info("###    START JOB    ###")
    logger.info("#######################")
    logger.info(
        'Add to queue "{subject}" for {subscribers} subscribers.'.format(
            subject=params["subject"],
            subscribers=len(params["subscribers"]),
        )
    )
    job = app.task_queue.enqueue(
        "tasks.background_task",
        kwargs=params,
        job_timeout=len(params["subscribers"]) * 30,
    )
    return {"job_id": job.id, "date": job.enqueued_at.isoformat()}


@routes_bp.app_errorhandler(HTTPException)
def handle_http_error(e):
    """
    Errors as JSON ({"message": ...}), as flask-restful did.
    """
    response = e.get_response()  # keeps headers, e.g. Allow on 405
    response.data = json.dumps({"message": e.description})
    response.content_type = "application/json"
    return response
