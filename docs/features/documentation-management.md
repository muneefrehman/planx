# Documentation and Template Management

> Status: Product-critical module; domain design pending. This document records intended scope, not implemented functionality.

## Purpose
Provide a managed library of documentation templates for different measures (*Maßnahmen*), programs, documentation types, durations and UE ranges. Authorized users can select, customize, reuse and generate documents for participants.

## Functional areas
1. **Template catalogue** - searchable/filterable templates with measure type, documentation type, UE/duration, language, category and status metadata.
2. **Template ownership** - distinguish platform-provided templates, organization templates and (if enabled) personal templates.
3. **Template editing** - edit content/layout and dynamic fields; save a customized copy without silently changing the original platform template.
4. **Versioning** - publish immutable template versions; generated documents retain the template-version reference used to create them.
5. **Generation** - merge validated participant, organization, appointment, attendance and coaching data into a selected template. Users review the result before finalizing.
6. **Document records** - retain generated documents and metadata in the organization's PlanX workspace, subject to permissions and retention rules.
7. **Export** - allow authorized users to download supported formats such as DOCX and PDF. A download is a local copy; it is not the canonical cloud record.

## Storage distinction
- Template definitions and metadata: PostgreSQL.
- Binary template files and generated files: private object storage, with metadata and authorization handled by the backend.
- Download: browser receives an authorized export; local device storage is outside PlanX's control.

Do not store document binaries in PostgreSQL unless a specific technical requirement justifies it. Do not expose public object-storage URLs for participant documents.

## Initial domain concepts to validate
- `measure_types` / measure catalogue
- `documentation_categories`
- `document_templates`
- `document_template_versions`
- `template_fields` (only if fields are not represented directly in the editor format)
- `generated_documents`
- `document_permissions` or existing role-based authorization rules

Every organization-owned record must be tenant-scoped. Platform templates need an explicit global ownership model. Final tables, constraints and storage policy must be designed before writing migrations.

## Decisions still required
- Which formats are editable in-browser (DOCX, HTML-based editor, or both)?
- Which file formats are accepted for upload?
- Can company admins overwrite a company template, or must every edit create a new version?
- Which template types are platform-maintained versus company-owned?
- Which roles can view, edit, publish, generate, download and delete documents?
- Retention, deletion, audit and export rules for sensitive participant data.
