using Microsoft.Kiota.Serialization.Json;
using Plasma.Sdk.Models;
using Plasma.Sdk.V1.ImportJobs.Item.Report;
using Xunit;

namespace Plasma.Sdk.Tests;

public sealed class ImportJobReportTests
{
    [Fact]
    public async Task Decodes_each_apply_report_difference_and_retirement_outcome()
    {
        using var fixture = File.OpenRead(Path.Combine(AppContext.BaseDirectory, "import-job-apply-report.json"));
        var node = await new JsonParseNodeFactory().GetRootParseNodeAsync("application/json", fixture);
        var report = node.GetObjectValue(ReportGetResponse.CreateFromDiscriminatorValue);
        Assert.NotNull(report);
        Assert.True(report.HasMore);
        Assert.Equal("opaque-next-page", report.NextCursor);

        Assert.NotNull(report.Data);
        Assert.Equal(5, report.Data.Count);
        var missing = Assert.IsType<ReconciliationDifferenceMissingInPlasma>(
            report.Data[0].ReconciliationDifferenceMissingInPlasma);
        Assert.Equal("new-part", missing.ExternalId);
        Assert.Equal(ReconciliationDifferenceMissingInPlasma_difference.Missing_in_plasma, missing.Difference);
        Assert.Equal("invalid_part", missing.ApplyError);

        var different = Assert.IsType<ReconciliationDifferenceDifferent>(report.Data[1].ReconciliationDifferenceDifferent);
        Assert.Equal("changed-part", different.ExternalId);
        Assert.Equal(ReconciliationDifferenceDifferent_difference.Different, different.Difference);
        Assert.Equal(new[] { "name", "description" }, different.ChangedFields);

        var retired = Assert.IsType<ReconciliationRetirementRetired>(
            Retirement(report.Data[2], "obsolete-part").ReconciliationRetirementRetired);
        Assert.Equal(ReconciliationRetirementRetired_status.Retired, retired.Status);

        var retained = Assert.IsType<ReconciliationRetirementNotRetired>(
            Retirement(report.Data[3], "retained-part").ReconciliationRetirementNotRetired);
        Assert.Equal(ReconciliationRetirementNotRetired_status.Not_retired, retained.Status);

        var failed = Assert.IsType<ReconciliationRetirementError>(
            Retirement(report.Data[4], "failed-part").ReconciliationRetirementError);
        Assert.Equal(ReconciliationRetirementError_status.Retirement_error, failed.Status);
        Assert.Equal("retirement_failed", failed.ErrorCode);
    }

    private static ReconciliationDifferenceMissingInSource.ReconciliationDifferenceMissingInSource_retirement Retirement(
        ReportGetResponse.ReportGetResponse_data row, string externalId)
    {
        var missing = Assert.IsType<ReconciliationDifferenceMissingInSource>(row.ReconciliationDifferenceMissingInSource);
        Assert.Equal(externalId, missing.ExternalId);
        Assert.Equal(ReconciliationDifferenceMissingInSource_difference.Missing_in_source, missing.Difference);
        return Assert.IsType<ReconciliationDifferenceMissingInSource.ReconciliationDifferenceMissingInSource_retirement>(
            missing.Retirement);
    }
}
