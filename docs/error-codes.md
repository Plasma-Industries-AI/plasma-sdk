# Public API v1 error codes

Generated from the [v1 OpenAPI spec](../spec/openapi.v1.json).

When a response has no Plasma error envelope, such as a redirect or a gateway HTML page, the SDK error code is empty. Python uses `None`, TypeScript uses `undefined`, and .NET uses `null`. Use the HTTP status to handle these responses.

The table lists typical statuses and default messages. At runtime, `internal_error` can use any 5xx status except 503, `http_error` uses the HTTP reason phrase, and `payload_too_large` can name the route's body limit.

| Code | HTTP status | Message |
| --- | --- | --- |
| `api_disabled` | 403 | API access is disabled |
| `bom_component_archived` | 409 | BOM component is archived |
| `bom_cycle` | 422 | BOM contains a cycle |
| `conflict` | 409 | Resource state conflicts with the request |
| `cursor_expired` | 410 | Cursor has expired |
| `dispatch_claimed` | 409 | Dispatch is already claimed |
| `dispatch_pending` | 409 | Operator already has a pending dispatch |
| `draft_exists` | 409 | A draft already exists |
| `evidence_expired` | 410 | Evidence media has expired |
| `external_release_out_of_order` | 409 | External releases must be mirrored oldest first |
| `forbidden` | 403 | Permission denied |
| `http_error` | 4xx | Request failed |
| `idempotency_in_progress` | 409 | A request with this idempotency key is in progress |
| `idempotency_key_reused` | 422 | Idempotency key was used for a different request |
| `import_capacity_exceeded` | 409 | Import capacity for this organization is in use |
| `insufficient_scope` | 403 | Insufficient scope |
| `internal_error` | 500 | Internal server error |
| `invalid_component` | 422 | Invalid BOM component |
| `invalid_cursor` | 400 | Invalid cursor |
| `invalid_external_actor` | 400 | Invalid external actor header |
| `invalid_request` | 400 | Invalid request |
| `invalid_row` | 400 | Invalid import row |
| `invalid_scope` | 400 | Invalid scope |
| `invalid_token` | 401 | A valid bearer token is required |
| `invalid_transition` | 409 | Invalid work order status transition |
| `invalid_upload` | 400 | Uploaded object does not match declared size or media type |
| `no_released_revision` | 404 | No released revision found |
| `no_source_system` | 403 | An active source system is required |
| `not_found` | 404 | Resource not found |
| `operation_has_work_instruction` | 409 | Operation already has a work instruction |
| `operation_not_on_work_order` | 409 | Operation is not on the work order |
| `operation_sequence_conflict` | 409 | Another operation on the plan already uses this sequence |
| `operations_full` | 409 | Operation limit reached |
| `operator_not_mapped` | 404 | Operator badge is not mapped to an active member |
| `part_in_use` | 409 | Part is in use |
| `part_number_taken` | 409 | Part number is already in use |
| `payload_too_large` | 413 | Payload exceeds 1 MB |
| `precondition_failed` | 412 | Resource version does not match |
| `precondition_required` | 428 | A resource version is required |
| `rate_limited` | 429 | Rate limit exceeded |
| `record_externally_owned` | 409 | Record is owned by an external system |
| `release_requires_operation` | 422 | Release requires an operation |
| `release_requires_plasma_ownership` | 403 | Externally owned revisions must be released in their owning system |
| `release_requires_replacement` | 422 | Release requires a replacement |
| `revision_busy` | 409 | Revision is busy |
| `revision_label_taken` | 409 | Revision label is already in use |
| `revision_not_draft` | 409 | Revision is not a draft |
| `revision_not_released` | 409 | Revision is not released |
| `serial_mismatch` | 409 | Serial does not match the work order |
| `service_unavailable` | 503 | Service is unavailable |
| `signature_rate_limited` | 429 | Too many signature attempts |
| `signature_reauth_failed` | 403 | Signature password was not accepted |
| `signature_unavailable` | 503 | Signature check is unavailable |
| `signing_request_not_pending` | 409 | Signing request is not pending |
| `too_many_rows` | 413 | Import row limit exceeded |
| `unsupported_import_kind` | 400 | No handler is available for this import kind |
| `unsupported_media_type` | 415 | Unsupported media type |
| `upload_not_found` | 409 | Uploaded object not found |
| `work_instruction_not_published` | 409 | Work instruction is not published |
| `work_instruction_on_other_operation` | 409 | Work instruction belongs to another operation |
| `work_instruction_on_other_part` | 409 | Work instruction belongs to another part |
| `work_order_busy` | 409 | Work order is busy |
| `work_order_closed` | 409 | Work order is closed |
| `work_order_number_taken` | 409 | Work order number is already in use |
