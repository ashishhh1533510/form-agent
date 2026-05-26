"""Tool definitions for the agent.

TOOL_SCHEMAS — JSON schemas Groq sees, in OpenAI format.
DISPATCH    — maps tool name to a Python function.
"""

from rag.retriever import retrieve
from google_forms.forms_client import (
    create_form as gf_create_form,
    add_questions_batch as gf_add_questions,
    get_form_url as gf_get_url,
)


# ---------- What the model sees ----------

TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "retrieve_survey_knowledge",
            "description": "Search the internal knowledge base for survey design principles and patterns. Use first to ground form design in best practices.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "What to search for, e.g. 'Likert scale design'",
                    }
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "create_form",
            "description": "Create a new empty Google Form. Returns the form_id needed for later calls.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "description": {"type": "string"},
                },
                "required": ["title", "description"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "add_questions_batch",
            "description": "Add multiple questions to an existing form in one call.",
            "parameters": {
                "type": "object",
                "properties": {
                    "form_id": {"type": "string"},
                    "questions": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "title": {"type": "string"},
                                "type": {
                                    "type": "string",
                                    "enum": [
                                        "short_text", "paragraph", "multiple_choice",
                                        "checkboxes", "dropdown", "linear_scale", "date",
                                    ],
                                },
                                "required": {"type": "boolean"},
                                "options": {
                                    "type": "array",
                                    "items": {"type": "string"},
                                },
                                "scale": {
                                    "type": "object",
                                    "properties": {
                                        "low": {"type": "integer"},
                                        "high": {"type": "integer"},
                                        "low_label": {"type": "string"},
                                        "high_label": {"type": "string"},
                                    },
                                },
                            },
                            "required": ["title", "type"],
                        },
                    },
                },
                "required": ["form_id", "questions"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_form_url",
            "description": "Get the editor URL and public responder URL for a form. Call this last.",
            "parameters": {
                "type": "object",
                "properties": {"form_id": {"type": "string"}},
                "required": ["form_id"],
            },
        },
    },
]


# ---------- What actually runs ----------

def _retrieve(args):
    return {"chunks": retrieve(args["query"], k=4)}

def _create_form(args):
    return gf_create_form(args["title"], args.get("description", ""))

def _add_questions(args):
    return gf_add_questions(args["form_id"], args["questions"])

def _get_url(args):
    return gf_get_url(args["form_id"])


DISPATCH = {
    "retrieve_survey_knowledge": _retrieve,
    "create_form": _create_form,
    "add_questions_batch": _add_questions,
    "get_form_url": _get_url,
}


def dispatch_tool(name: str, args: dict) -> dict:
    """Run a tool by name. Returns dict (or {'error': ...} on failure)."""
    if name not in DISPATCH:
        return {"error": f"Unknown tool: {name}"}
    try:
        return DISPATCH[name](args)
    except Exception as e:
        return {"error": f"{type(e).__name__}: {e}"}