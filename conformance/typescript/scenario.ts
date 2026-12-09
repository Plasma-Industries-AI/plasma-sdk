import { randomUUID } from "node:crypto";
import { setTimeout as wait } from "node:timers/promises";
import { clientCredentials, iteratePages, PlasmaApiError, PlasmaClient } from "@plasma-industries-ai/sdk";

class ScenarioFailure extends Error {}

function requireCondition(condition: unknown, message: string): asserts condition {
  if (!condition) throw new ScenarioFailure(message);
}

async function within<T>(ms: number, message: string, check: () => Promise<T>): Promise<T> {
  let timer: ReturnType<typeof setTimeout> | undefined;
  try {
    const timeout = new Promise<never>((_, reject) => {
      timer = setTimeout(() => reject(new ScenarioFailure(message)), ms);
    });
    return await Promise.race([check(), timeout]);
  } finally {
    clearTimeout(timer);
  }
}

function partBody(externalId: string, name = "SDK conformance part"): { name: string; partNumber: string } {
  return { name, partNumber: externalId };
}

async function auth(client: PlasmaClient): Promise<void> {
  const page = await client.v1.parts.get({ queryParameters: { limit: 1 } });
  requireCondition(Array.isArray(page?.data), "protected parts page did not decode");
}

async function paging(client: PlasmaClient, runId: string, ownedIds: Set<string>): Promise<void> {
  const fixtures = [];
  for (let number = 0; number < 3; number++) {
    const externalId = `page-${number}-${runId}`;
    const { value } = await client.upsertPart(externalId, partBody(externalId));
    const { id, sourceSystemId, updatedAt } = value ?? {};
    requireCondition(id && sourceSystemId && updatedAt && Number.isFinite(updatedAt.getTime()), "incomplete paging fixture");
    fixtures.push({ id, sourceSystemId, updatedAt });
  }

  const expected = new Set(fixtures.map(({ id }) => id));
  const sourceSystem = fixtures[0].sourceSystemId;
  requireCondition(expected.size === 3, "fixture upserts did not return three distinct IDs");
  requireCondition(fixtures.every((part) => part.sourceSystemId === sourceSystem), "fixtures have different source systems");
  for (const id of expected) ownedIds.add(id);
  const updatedSince = new Date(Math.min(...fixtures.map(({ updatedAt }) => updatedAt.getTime())) - 1_000);

  for (;;) {
    const seen = new Set<string>();
    let pages = 0;
    for await (const part of iteratePages(async (cursor) => {
      const page = await client.v1.parts.get({ queryParameters: { cursor, limit: 1, sourceSystem, updatedSince } });
      requireCondition(page?.data, "parts page did not decode");
      requireCondition(page.data.length <= 1, "parts page exceeded the requested size");
      pages++;
      return page;
    })) {
      requireCondition(part.id && !seen.has(part.id), "parts traversal returned a missing or repeated ID");
      seen.add(part.id);
    }
    if ([...expected].every((id) => seen.has(id))) {
      requireCondition(pages >= 2, "parts traversal did not cross a page boundary");
      return;
    }
    await wait(1_000);
  }
}

async function idempotentUpsert(client: PlasmaClient, externalId: string, ownedIds: Set<string>): Promise<void> {
  const body = partBody(externalId);
  const config = { headers: { "Idempotency-Key": randomUUID() } };
  const created = await client.upsertPart(externalId, body, undefined, config);
  const replay = await client.upsertPart(externalId, body, undefined, config);
  const id = created.value?.id;
  requireCondition(id && replay.value?.id === id, "upsert replay did not identify the original record");

  const listed = [];
  for await (const part of client.listParts({ partNumber: externalId, limit: 1 })) listed.push(part.id);
  requireCondition(listed.length === 1 && listed[0] === id, "expected exactly one listed fixture");
  ownedIds.add(id);
}

async function ifMatch(client: PlasmaClient, externalId: string, ownedIds: Set<string>): Promise<void> {
  const { value, etag } = await client.upsertPart(externalId, partBody(externalId));
  requireCondition(value?.id && etag, "fixture upsert returned no ID or ETag");
  ownedIds.add(value.id);

  const updated = await client.upsertPart(externalId, partBody(externalId, "Updated"), etag);
  requireCondition(updated.value?.id === value.id && updated.value.name === "Updated", "conditional update did not apply");
  requireCondition(updated.etag && updated.etag !== etag, "conditional update did not advance the ETag");

  try {
    await client.upsertPart(externalId, partBody(externalId, "Stale"), etag);
  } catch (error) {
    requireCondition(error instanceof PlasmaApiError && error.status === 412 && error.code === "precondition_failed",
      "expected a typed HTTP 412 precondition_failed error");
    return;
  }
  throw new ScenarioFailure("stale update succeeded");
}

async function drainFeed(
  client: PlasmaClient,
  cursor: string | undefined,
  ownedIds: ReadonlySet<string>,
  priorIds: ReadonlySet<string>,
): Promise<{ cursor: string | undefined; seen: Set<string> }> {
  const seen = new Set(priorIds);
  const cursors = new Set([cursor]);
  for (;;) {
    const page = await client.v1.changes.get({ queryParameters: { cursor, limit: 1_000 } });
    requireCondition(page?.data, "change feed page did not decode");
    for (const event of page.data) {
      requireCondition(event.id && event.recordType && event.recordId && event.op && event.changedAt,
        "change feed returned an incomplete event");
      requireCondition(!seen.has(event.id), "change feed replayed an event");
      requireCondition(!ownedIds.has(event.recordId), "change feed included a part written by its own source");
      seen.add(event.id);
    }
    const nextCursor = page.nextCursor ?? undefined;
    if (!page.hasMore) return { cursor: nextCursor, seen };
    requireCondition(nextCursor && !cursors.has(nextCursor), "change feed cursor did not advance");
    cursors.add(nextCursor);
    cursor = nextCursor;
  }
}

async function changeFeed(client: PlasmaClient, externalId: string, ownedIds: Set<string>): Promise<void> {
  const checkpoint = await drainFeed(client, undefined, ownedIds, new Set());
  const { value } = await client.upsertPart(externalId, partBody(externalId));
  requireCondition(value?.id, "feed fixture upsert returned no part ID");
  ownedIds.add(value.id);

  await within(15_000, "timed out waiting for the change-feed cursor to advance", async () => {
    for (;;) {
      const resumed = await drainFeed(client, checkpoint.cursor, ownedIds, checkpoint.seen);
      if (resumed.cursor && resumed.cursor !== checkpoint.cursor) return;
      await wait(1_000);
    }
  });
}

async function importReport(client: PlasmaClient, externalId: string): Promise<void> {
  const job = await client.v1.importJobs.post({
    kind: "reconcile",
    dryRun: true,
    rows: [{
      recordType: "part",
      payload: { additionalData: { external_id: externalId, fields: { name: "Proposed name", part_number: externalId } } },
    }],
  });
  requireCondition(job?.id, "import job returned no ID");
  const route = client.v1.importJobs.byId(job.id);
  for (;;) {
    const status = await route.get();
    requireCondition(status?.status, "import job status did not decode");
    if (status.status === "succeeded" || status.status === "failed" || status.status === "cancelled") {
      requireCondition(status.status === "succeeded" && status.failedCount === 0, "import job did not succeed");
      break;
    }
    await wait(1_000);
  }

  for await (const row of iteratePages((cursor) => route.report.get({ queryParameters: { cursor } }))) {
    if ("difference" in row && row.difference === "different" && row.externalId === externalId) {
      requireCondition("changedFields" in row && row.changedFields?.includes("name"), "report omitted the changed name");
      return;
    }
  }
  throw new ScenarioFailure("report omitted the typed difference for the fixture");
}

let step = "auth";
try {
  const { PLASMA_BASE_URL: baseUrl, PLASMA_CLIENT_ID: clientId, PLASMA_CLIENT_SECRET: clientSecret } = process.env;
  requireCondition(baseUrl && clientId && clientSecret, "the runner inputs are required");
  requireCondition(new URL(baseUrl).pathname === "/" && !baseUrl.endsWith("/"), "expected an API origin without a trailing slash");
  const client = new PlasmaClient({
    baseUrl,
    auth: clientCredentials({ clientId, clientSecret, scopes: ["parts:read", "parts:write", "sync:read", "sync:write"] }),
  });
  const runId = randomUUID();
  const ownedIds = new Set<string>();
  const replayId = `replay-${runId}`;
  const checks = [
    ["auth", () => auth(client), 120_000],
    ["paging", () => paging(client, runId, ownedIds), 180_000],
    ["idempotent-upsert", () => idempotentUpsert(client, replayId, ownedIds), 120_000],
    ["if-match", () => ifMatch(client, `version-${runId}`, ownedIds), 120_000],
    ["change-feed", () => changeFeed(client, `feed-${runId}`, ownedIds), 120_000],
    ["import-report", () => importReport(client, replayId), 120_000],
  ] as const;
  for (const [name, check, timeout] of checks) {
    step = name;
    await within(timeout, "timed out", check);
    console.log(`PASS ${step}`);
  }
} catch (error) {
  const detail = error instanceof ScenarioFailure ? error.message
    : error instanceof PlasmaApiError ? `SDK request failed (HTTP ${error.status})`
    : "SDK scenario failed";
  process.stderr.write(`${step}: ${detail}\n`, () => process.exit(1));
}
