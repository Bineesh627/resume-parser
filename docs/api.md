# Resume Parser API

Flask REST API defined in [`service.py`](../service.py). Run it with:

```bash
python service.py
```

The server listens on `http://localhost:5001` (`0.0.0.0:5001` in code).

![Request and response flow](api-docs.svg)

## Verified endpoints

These are the routes actually registered in `service.py`:

| Method | Path | Purpose |
| :--- | :--- | :--- |
| `GET` | `/health` | Health check |
| `POST` | `/api/v1/parse` | Parse an uploaded document into Markdown and raw JSON |
| `POST` | `/api/v1/extract` | Run the full extraction pipeline and return structured candidate JSON |
| `POST` | `/api/v1/validate` | Validate candidate JSON and compute total experience |
| `POST` | `/api/v1/summary` | Return or generate a short candidate summary |

> Note: the README endpoint table also lists `POST /api/v1/embedding`, but no such
> route is registered in `service.py`, so it is not documented here as an available
> endpoint. In the current pipeline `embedding_status` is returned as `false`.

Supported resume formats are PDF, DOCX, TXT and images (PNG, JPG/JPEG, TIFF, BMP),
converted with Docling (`parser_core/parser.py`) with a native fallback extractor
when Docling is unavailable. Unsupported extensions, empty or oversized files,
password-protected PDFs and corrupted files raise typed parser errors (see
[Errors](#errors)).

---

## `GET /health`

No request body.

**Response `200`**

```json
{
  "status": "healthy",
  "service": "resume-parser",
  "docling_available": true,
  "mode": "docling_only"
}
```

| Field | Type | Notes |
| :--- | :--- | :--- |
| `status` | string | Always `"healthy"` in the current handler |
| `service` | string | `"resume-parser"` |
| `docling_available` | boolean | Hard-coded `true` in the current handler |
| `mode` | string | `"docling_only"` |

```bash
curl http://localhost:5001/health
```

---

## `POST /api/v1/parse`

Upload and parse a resume into raw text/Markdown using Docling. This endpoint does
not run entity extraction, normalization or validation.

**Request** (`multipart/form-data`)

| Field | Type | Required | Notes |
| :--- | :--- | :--- | :--- |
| `file` | file | Yes | Resume document. A plain form field named `file` is also accepted and encoded as UTF-8. The uploaded filename determines the format; it defaults to `document.pdf` when no filename is present. |

```bash
curl -X POST http://localhost:5001/api/v1/parse \
  -F "file=@sample_resume.pdf"
```

**Response `200`**

```json
{
  "success": true,
  "filename": "sample_resume.pdf",
  "markdown": "# Candidate Name\n\n...",
  "parsed_json": {
    "metadata": {
      "file_name": "sample_resume.pdf",
      "file_extension": ".pdf",
      "pages_count": 1,
      "parser_used": "docling"
    },
    "content": {
      "plain_text": "...",
      "markdown": "...",
      "tables": []
    }
  }
}
```

| Field | Type | Notes |
| :--- | :--- | :--- |
| `success` | boolean | `true` on success |
| `filename` | string | Uploaded filename |
| `markdown` | string | Markdown rendering of the parsed document |
| `parsed_json.metadata.file_name` | string | Parsed file name |
| `parsed_json.metadata.file_extension` | string | Lowercase extension, e.g. `.pdf` |
| `parsed_json.metadata.pages_count` | integer | Page count (1 for the fallback parser) |
| `parsed_json.metadata.parser_used` | string | `"docling"` or `"fallback"` |
| `parsed_json.content.plain_text` | string | Extracted plain text |
| `parsed_json.content.markdown` | string | Markdown content |
| `parsed_json.content.tables` | array | Tables exported by Docling; empty for the fallback parser |

**Errors**

| Status | Body | When |
| :--- | :--- | :--- |
| `400` | `{"success": false, "error": "No file uploaded in request."}` | No `file` part or form field, or it is empty |
| `400` | `{"success": false, "error_code": "<code>", "message": "<detail>"}` | Typed parser error, e.g. `UNSUPPORTED_FORMAT`, `PASSWORD_PROTECTED`, `INVALID_DOCUMENT`, `CORRUPTED_FILE` |
| `500` | `{"success": false, "error_code": "SERVER_ERROR", "message": "<detail>"}` | Unexpected server error |

---

## `POST /api/v1/extract`

Full pipeline: Docling parsing, entity extraction, normalization, validation and
structured candidate JSON (orchestrated by `services/resume_service.py`).

**Request**

One of:

| Input | Type | Notes |
| :--- | :--- | :--- |
| `file` | file (`multipart/form-data`) | Resume document; filename defaults to `resume.txt` |
| `file` | form field | Plain text, encoded as UTF-8 |
| `text` | JSON string | `{"text": "<resume text>"}` with a JSON content type |

| Query parameter | Type | Default | Notes |
| :--- | :--- | :--- | :--- |
| `save_artifacts` | string | `"true"` | Set to `false` to skip saving the upload and the extracted `.txt` / `.md` / `.json` artifacts to storage. Any other value keeps saving enabled. |

```bash
curl -X POST "http://localhost:5001/api/v1/extract?save_artifacts=false" \
  -F "file=@sample_resume.pdf"
```

**Response `200`**

```json
{
  "success": true,
  "message": "Resume processed successfully",
  "processing_time_seconds": 0.123,
  "data": {
    "candidate": {
      "name": "",
      "email": "",
      "phone": "",
      "location": "",
      "linkedin": "",
      "github": "",
      "portfolio": "",
      "summary": "",
      "skills": [],
      "education": [],
      "experience": [],
      "projects": [],
      "certifications": [],
      "languages": [],
      "publications": [],
      "total_experience": 0.0,
      "years_of_experience": 0.0,
      "embedding_status": false,
      "recruiter_insights": null
    },
    "markdown": "# Candidate Name\n\n..."
  },
  "errors": []
}
```

| Field | Type | Notes |
| :--- | :--- | :--- |
| `success` | boolean | `true` on success |
| `message` | string | `"Resume processed successfully"` on success |
| `processing_time_seconds` | number | Pipeline processing time |
| `data.candidate` | object | Structured candidate, see below |
| `data.markdown` | string | Markdown rendering with the candidate name as the top heading |
| `errors` | array of string | Validation warnings (for example invalid email/phone/URL, missing name or email, or an experience start date after its end date). Empty when validation passes cleanly. |

**`data.candidate` fields** (Pydantic schema in `schemas/candidate.py`)

| Field | Type |
| :--- | :--- |
| `name`, `email`, `phone`, `location`, `linkedin`, `github`, `portfolio`, `summary` | string |
| `skills` | array of `{name, category, proficiency, years_experience}` |
| `education` | array of `{institution, degree, field_of_study, start_date, end_date, gpa, location, honors}` |
| `experience` | array of `{company, title, location, start_date, end_date, is_current, description, bullet_points, skills_used, duration_months}` |
| `projects` | array of `{name, description, technologies, link, start_date, end_date, highlights}` |
| `certifications` | array of `{name, issuer, issue_date, expiration_date, credential_id, credential_url, description, bullet_points}` |
| `languages` | array of `{language, proficiency}` |
| `publications` | array of string |
| `total_experience`, `years_of_experience` | number (years; overlapping experience intervals are merged before totalling) |
| `embedding_status` | boolean (`false` in the current pipeline) |
| `recruiter_insights` | object or `null` (`null` in the current pipeline) |

Optional nested fields are returned as `null` when not extracted, and list fields
default to `[]`.

**Errors**

| Status | Body | When |
| :--- | :--- | :--- |
| `400` | `{"success": false, "error": "No file uploaded."}` | No file, form field or JSON `text`, or it is empty |
| `400` | `{"success": false, "message": "<detail>", "error_code": "<code>", "processing_time_seconds": 0.0, "data": {}, "errors": ["<detail>"]}` | Pipeline failure. `error_code` is a typed parser code (see [Errors](#errors)) or `INTERNAL_ERROR` for unexpected failures. |

---

## `POST /api/v1/validate`

Validate candidate JSON fields and compute total experience
(`parser_core/validator.py`).

**Request** (`application/json`): the candidate data object to validate. The
validator reads, among others, `personal.name`, `personal.email`,
`personal.phone`, URL fields such as `personal.linkedin`, and the `experience`
list used for the total-experience calculation. An empty or missing JSON body is
treated as `{}`.

```bash
curl -X POST http://localhost:5001/api/v1/validate \
  -H "Content-Type: application/json" \
  -d '{"personal": {"name": "Jane Doe", "email": "jane@example.com"}, "experience": []}'
```

**Response `200`**

| Field | Type | Notes |
| :--- | :--- | :--- |
| `is_valid` | boolean | `true` when there are no warnings |
| `warnings` | array of string | For example `Invalid email format: '...'`, `Phone number seems invalid or too short: '...'`, `Invalid URL format for <field>: '...'`, `Candidate name is missing.`, `Candidate email address is missing.`, or an experience start date after its end date |
| `total_experience` | number | Total years of experience, with overlapping intervals merged |
| `validated_data` | object | The validated candidate data, including `total_experience` |

This handler always returns `200` for a JSON payload; validation problems are
reported in `warnings` rather than as an HTTP error.

---

## `POST /api/v1/summary`

Return the candidate summary, or a generated one-line profile when none is present.

**Request** (`application/json`): candidate data object. The handler reads
`summary`, `personal.name` and `total_experience`. An empty or missing JSON body
is treated as `{}`.

```bash
curl -X POST http://localhost:5001/api/v1/summary \
  -H "Content-Type: application/json" \
  -d '{"personal": {"name": "Jane Doe"}, "total_experience": 5.0}'
```

**Response `200`**

```json
{
  "summary": "Jane Doe - Professional profile with 5.0 years of experience."
}
```

| Field | Type | Notes |
| :--- | :--- | :--- |
| `summary` | string | The request's `summary` if non-empty; otherwise `"<name> - Professional profile with <total_experience> years of experience."`, where `name` defaults to `Candidate` and `total_experience` defaults to `0.0` |

---

## Errors

Typed parser errors come from `parser_core/utils.py` and surface as `error_code`
values on `/api/v1/parse` and `/api/v1/extract`:

| `error_code` | Meaning |
| :--- | :--- |
| `INVALID_DOCUMENT` | Empty or invalid document, missing file path, or file size above the configured maximum |
| `PASSWORD_PROTECTED` | PDF is encrypted or password-protected |
| `CORRUPTED_FILE` | Document is corrupted or unreadable |
| `UNSUPPORTED_FORMAT` | File extension is not in the supported set |
| `INTERNAL_ERROR` | Base/unexpected parser or pipeline error (`/api/v1/extract`) |
| `SERVER_ERROR` | Unexpected server error (`/api/v1/parse` only) |

There is no authentication on these routes in the current `service.py`.
