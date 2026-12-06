import { clientCredentials, PlasmaClient, withEtag } from "./index.js";

const { PLASMA_API_URL, PLASMA_TOKEN_ISSUER, PLASMA_CLIENT_ID, PLASMA_CLIENT_SECRET } = process.env;
const [externalId, existingPartId] = process.argv.slice(2);
if (!PLASMA_API_URL || !PLASMA_CLIENT_ID || !PLASMA_CLIENT_SECRET || !externalId) {
  throw new Error("Set PLASMA_API_URL, PLASMA_CLIENT_ID and PLASMA_CLIENT_SECRET, then pass an external ID");
}

const client = new PlasmaClient({
  baseUrl: PLASMA_API_URL,
  tokenIssuer: PLASMA_TOKEN_ISSUER,
  auth: clientCredentials({ clientId: PLASMA_CLIENT_ID, clientSecret: PLASMA_CLIENT_SECRET, scopes: ["parts:read", "parts:write"] }),
});

for await (const part of client.listParts()) {
  console.log(part.id, part.partNumber, part.name);
}

let etag: string | undefined;
if (existingPartId) {
  ({ etag } = await withEtag((config) => client.v1.parts.byId(existingPartId).get(config)));
  if (!etag) throw new Error("The existing part response did not include an ETag");
}

const { value: part } = await client.upsertPart(externalId, { name: "Example part" }, etag);
console.log("Upserted", part?.id);
