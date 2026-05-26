"""Wrapper around the Google Forms API.

Three things the agent will call:
- create_form(title, description) → returns {"form_id": ...}
- add_questions_batch(form_id, questions) → adds N questions in one call
- get_form_url(form_id) → returns editor + responder URLs
"""

from google_forms.auth import forms_service


# ---------- Convert our question format into the Forms API format ----------

def _question_to_item(q: dict) -> dict:
    """Convert one question dict to a Forms API 'item' object."""
    q_type = q.get("type", "short_text")
    question_obj = {"required": bool(q.get("required", False))}

    if q_type == "short_text":
        question_obj["textQuestion"] = {"paragraph": False}

    elif q_type == "paragraph":
        question_obj["textQuestion"] = {"paragraph": True}

    elif q_type in ("multiple_choice", "checkboxes", "dropdown"):
        type_map = {
            "multiple_choice": "RADIO",
            "checkboxes": "CHECKBOX",
            "dropdown": "DROP_DOWN",
        }
        options = q.get("options") or []
        question_obj["choiceQuestion"] = {
            "type": type_map[q_type],
            "options": [{"value": opt} for opt in options],
            "shuffle": False,
        }

    elif q_type == "linear_scale":
        s = q.get("scale", {})
        question_obj["scaleQuestion"] = {
            "low": s.get("low", 1),
            "high": s.get("high", 5),
            "lowLabel": s.get("low_label", ""),
            "highLabel": s.get("high_label", ""),
        }

    elif q_type == "date":
        question_obj["dateQuestion"] = {"includeTime": False, "includeYear": True}

    else:
        # Unknown type → fall back to short text instead of crashing
        question_obj["textQuestion"] = {"paragraph": False}

    return {
        "title": q.get("title", "Untitled question"),
        "questionItem": {"question": question_obj},
    }


# ---------- Public functions ----------

def create_form(title: str, description: str = "") -> dict:
    """Create an empty form. Description has to be set separately
    because the Forms API doesn't let you set it during creation."""
    service = forms_service()
    created = service.forms().create(body={"info": {"title": title}}).execute()
    form_id = created["formId"]

    if description:
        service.forms().batchUpdate(
            formId=form_id,
            body={
                "requests": [{
                    "updateFormInfo": {
                        "info": {"description": description},
                        "updateMask": "description",
                    }
                }]
            },
        ).execute()

    return {"form_id": form_id, "title": title}


def add_questions_batch(form_id: str, questions: list[dict]) -> dict:
    """Add a list of questions to an existing form in one API call."""
    requests = [
        {"createItem": {"item": _question_to_item(q), "location": {"index": i}}}
        for i, q in enumerate(questions)
    ]

    forms_service().forms().batchUpdate(
        formId=form_id, body={"requests": requests},
    ).execute()

    return {"added": len(requests), "form_id": form_id}


def get_form_url(form_id: str) -> dict:
    """Return both URLs for a form."""
    info = forms_service().forms().get(formId=form_id).execute()
    return {
        "form_id": form_id,
        "editor_url": f"https://docs.google.com/forms/d/{form_id}/edit",
        "responder_url": info.get("responderUri"),
    }