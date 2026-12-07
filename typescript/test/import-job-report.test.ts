import { readFile } from "node:fs/promises";
import { JsonParseNodeFactory } from "@microsoft/kiota-serialization-json";
import { expect, it } from "vitest";
import {
  createReportGetResponseFromDiscriminatorValue,
  type ReportGetResponse,
} from "../generated/v1/importJobs/item/report/index.js";

it("decodes each apply report difference and retirement outcome", async () => {
  const fixture = new URL("../../tests/fixtures/import-job-apply-report.json", import.meta.url);
  const content = Uint8Array.from(await readFile(fixture)).buffer;
  const node = new JsonParseNodeFactory().getRootParseNode("application/json", content);
  const report = node.getObjectValue<ReportGetResponse>(createReportGetResponseFromDiscriminatorValue);

  expect(report).toEqual({
    data: [
      { externalId: "new-part", difference: "missing_in_plasma", applyError: "invalid_part" },
      { externalId: "changed-part", difference: "different", changedFields: ["name", "description"] },
      { externalId: "obsolete-part", difference: "missing_in_source", retirement: { status: "retired" } },
      { externalId: "retained-part", difference: "missing_in_source", retirement: { status: "not_retired" } },
      {
        externalId: "failed-part",
        difference: "missing_in_source",
        retirement: { status: "retirement_error", errorCode: "retirement_failed" },
      },
    ],
    hasMore: true,
    nextCursor: "opaque-next-page",
  });
});
