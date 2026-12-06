# -*- coding: utf-8 -*-

import io
import json


def test_route_accept_only_post(client):
    # Given
    payload = json.dumps({})

    # When
    response = client.get(
        "/add-to-queue",
        headers={"Content-Type": "application/json"},
        data=payload,
    )

    # Then
    assert response.status_code == 405
    assert response.headers["Allow"] == "OPTIONS, POST"
    assert response.json == {
        "message": "The method is not allowed for the requested URL."
    }


def test_route_does_not_accept_empty_request(client):
    # Given
    payload = json.dumps({})

    # When
    response = client.post(
        "/add-to-queue",
        headers={"Content-Type": "application/json"},
        data=payload,
    )

    # Then
    assert response.status_code == 400
    assert response.json["message"] == {
        "channel_url": "Missing required parameter in the JSON body or the post body or the query string"  # noqa
    }


def test_route_return_queue_infos(client):
    # Given

    payload = json.dumps(
        {
            "channel_url": "http://foo.com",
            "subscribers": ["foo", "bar"],
            "subject": "subject",
            "mfrom": "foo@bar.com",
            "send_uid": "asdfghjkl",
            "text": "...",
        }
    )

    # When
    response = client.post(
        "/add-to-queue",
        headers={"Content-Type": "application/json"},
        data=payload,
    )
    # Then
    assert response.status_code == 200
    assert "job_id" in response.json
    assert "date" in response.json


def test_route_accepts_multipart_form_with_attachments(client, app):
    # Given
    data = {
        "channel_url": "http://foo.com",
        "subscribers": ["foo@bar.com", "bar@foo.com"],
        "subject": "subject",
        "mfrom": "foo@bar.com",
        "send_uid": "asdfghjkl",
        "text": "...",
        "report.txt": (io.BytesIO(b"attachment content"), "report.txt", "text/plain"),
    }

    # When
    response = client.post(
        "/add-to-queue", data=data, content_type="multipart/form-data"
    )

    # Then
    assert response.status_code == 200
    job = app.task_queue.fetch_job(response.json["job_id"])
    assert job.kwargs["subscribers"] == ["foo@bar.com", "bar@foo.com"]
    assert job.kwargs["attachments"] == [
        {
            "content_type": "text/plain",
            "filename": "report.txt",
            "data": b"attachment content",
        }
    ]


def test_route_rejects_malformed_json(client):
    # When
    response = client.post(
        "/add-to-queue",
        headers={"Content-Type": "application/json"},
        data="{not json",
    )

    # Then
    assert response.status_code == 400


def test_route_rejects_unknown_arguments(client):
    # When
    response = client.post(
        "/add-to-queue?foo=1",
        headers={"Content-Type": "application/json"},
        data=json.dumps(
            {
                "channel_url": "http://foo.com",
                "subscribers": ["foo@bar.com"],
                "subject": "subject",
                "mfrom": "foo@bar.com",
                "send_uid": "asdfghjkl",
                "text": "...",
                "bar": "baz",
            }
        ),
    )

    # Then
    assert response.status_code == 400
    assert response.json == {"message": "Unknown arguments: bar, foo"}


def test_route_rejects_json_body_that_is_not_an_object(client):
    # When
    response = client.post(
        "/add-to-queue",
        headers={"Content-Type": "application/json"},
        data=json.dumps(["foo", "bar"]),
    )

    # Then
    assert response.status_code == 400
    assert response.json == {"message": "The JSON body must be an object."}
