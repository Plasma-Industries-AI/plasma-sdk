# TypeScript SDK helpers

Follow the [sandbox quickstart](../../docs/quickstart.md) to run the sample. For an existing mapping, pass the mapped Plasma part ID as a second argument. The script reads that part and sends its ETag as the update precondition. The SDK returns the written record and its new ETag, which can be reused for the next update.
