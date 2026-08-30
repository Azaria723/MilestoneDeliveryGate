import { createClient } from "../../OpenSourceMicroBounty/frontend/node_modules/genlayer-js/dist/index.js";
import { studionet } from "../../OpenSourceMicroBounty/frontend/node_modules/genlayer-js/dist/chains/index.js";
import { createHash } from "node:crypto";

const contract = process.env.CONTRACT_ADDRESS || "0x788cA21C916358e6A7cbBE8C1249db095909a1Af";
const expectedHash = "26a0e53f4f04e24a792d178439a245cc478221e0e220df07f475ea3129e6b5ba";
const client = createClient({ chain: studionet });
const schema = await client.getContractSchema(contract);
const code = await client.getContractCode(contract);
const sourceHash = createHash("sha256").update(code, "utf8").digest("hex");
const methods = Object.keys(schema || {}).sort();
console.log(`contract=${contract}`);
console.log(`chain_id=${studionet.id}`);
console.log(`schema_methods=${JSON.stringify(methods)}`);
console.log(`deployed_source_sha256=${sourceHash}`);
console.log(`expected_source_sha256=${expectedHash}`);
console.log(`source_parity=${sourceHash === expectedHash}`);
console.log(`counts=${await client.readContract({ address: contract, functionName: "get_counts", args: [] })}`);

