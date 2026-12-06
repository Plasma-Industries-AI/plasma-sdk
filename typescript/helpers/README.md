# TypeScript SDK helpers

From `typescript/` with Node.js 22.12+, 24, or 26+, run `npm ci` and `npm run build`. Set `PLASMA_API_URL`, `PLASMA_CLIENT_ID`, and `PLASMA_CLIENT_SECRET` for a service principal linked to a source system and authorized for `parts:read` and `parts:write`. Set `PLASMA_TOKEN_ISSUER` if the OAuth issuer has a different URL.

Run `node dist/helpers/list-and-upsert.js <external-id>` to list parts and create one for an external ID. For an existing mapping, pass the mapped Plasma part ID as a second argument. The script reads that part and sends its ETag as the update precondition. The SDK returns the written record and its new ETag, which can be reused for the next update.
