from pathlib import Path

from kiota_serialization_json.json_parse_node_factory import JsonParseNodeFactory

from python.generated.v1.import_jobs.item.report.report_get_response import ReportGetResponse


def test_decodes_each_apply_report_difference_and_retirement_outcome():
    fixture = Path(__file__).resolve().parents[2] / "tests/fixtures/import-job-apply-report.json"
    node = JsonParseNodeFactory().get_root_parse_node("application/json", fixture.read_bytes())
    report = node.get_object_value(ReportGetResponse)

    assert report.has_more is True
    assert report.next_cursor == "opaque-next-page"
    new, changed, obsolete, retained, failed = report.data

    missing = new.reconciliation_difference_missing_in_plasma
    assert (missing.external_id, missing.difference.value, missing.apply_error) == (
        "new-part", "missing_in_plasma", "invalid_part",
    )
    different = changed.reconciliation_difference_different
    assert (different.external_id, different.difference.value, different.changed_fields) == (
        "changed-part", "different", ["name", "description"],
    )

    for row, external_id in (
        (obsolete, "obsolete-part"),
        (retained, "retained-part"),
        (failed, "failed-part"),
    ):
        missing = row.reconciliation_difference_missing_in_source
        assert (missing.external_id, missing.difference.value) == (external_id, "missing_in_source")

    retired = obsolete.reconciliation_difference_missing_in_source.retirement.reconciliation_retirement_retired
    not_retired = retained.reconciliation_difference_missing_in_source.retirement.reconciliation_retirement_not_retired
    error = failed.reconciliation_difference_missing_in_source.retirement.reconciliation_retirement_error
    assert retired.status.value == "retired"
    assert not_retired.status.value == "not_retired"
    assert (error.status.value, error.error_code) == ("retirement_error", "retirement_failed")
