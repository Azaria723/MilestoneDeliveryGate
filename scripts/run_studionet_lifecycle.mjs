import { createClient } from "../../OpenSourceMicroBounty/frontend/node_modules/genlayer-js/dist/index.js";
import { studionet } from "../../OpenSourceMicroBounty/frontend/node_modules/genlayer-js/dist/chains/index.js";
import { TransactionStatus } from "../../OpenSourceMicroBounty/frontend/node_modules/genlayer-js/dist/types/index.js";
import { privateKeyToAccount } from "../../OpenSourceMicroBounty/frontend/node_modules/viem/_esm/accounts/index.js";

const contract = process.env.CONTRACT_ADDRESS;
const sponsorKey = process.env.SPONSOR_PRIVATE_KEY;
const granteeKey = process.env.GRANTEE_PRIVATE_KEY;
if (!/^0x[0-9a-fA-F]{40}$/.test(contract || "")) throw new Error("Set CONTRACT_ADDRESS");
if (!sponsorKey || !granteeKey) throw new Error("Set SPONSOR_PRIVATE_KEY and GRANTEE_PRIVATE_KEY");

const account = (key) => privateKeyToAccount(key.startsWith("0x") ? key : `0x${key}`);
const sponsor = account(sponsorKey);
const grantee = account(granteeKey);
const reader = createClient({ chain: studionet });
const writer = (who) => createClient({ chain: studionet, account: who });
const read = async (functionName, args = []) => reader.readContract({ address: contract, functionName, args });
const parse = async (functionName, args = []) => JSON.parse(await read(functionName, args));
const transactions = [];

const write = async (who, functionName, args = []) => {
  const hash = await writer(who).writeContract({ address: contract, functionName, args });
  console.log(`${functionName}: ${hash}`);
  let receipt;
  for (let attempt = 1; attempt <= 20; attempt++) {
    try {
      receipt = await reader.waitForTransactionReceipt({ hash, status: TransactionStatus.FINALIZED });
      break;
    } catch (error) {
      if (attempt === 20) throw error;
      console.log(`${functionName}_receipt_retry=${attempt}:${error.shortMessage || error.message}`);
      await new Promise((resolve) => setTimeout(resolve, 5000));
    }
  }
  console.log(`${functionName}_status=${receipt.status_name || receipt.status}`);
  transactions.push({ functionName, hash });
  return hash;
};

const evidenceCommit = "0fb20d1019b6a1a96113849b93a19810090716a3";
const charterDigest = "aef3c923cab2d0e5f815da680da1080653ab4f95ca9e524480c129b0959299a3";
const completeDigest = "d53ed49b28332e147aa9c7d194c510437486ce1139bd66f384e039b5f670ba9f";
const partialDigest = "4956d51bde2a3ee93e27253e196a61f62e7e638c19ef62605031c94a953f51fd";
const repo = "Azaria723/MilestoneDeliveryGate";
const summary = "Export, tests, and documentation must all be evidenced.";

console.log(`contract=${contract}`);
console.log(`sponsor=${sponsor.address}`);
console.log(`grantee=${grantee.address}`);
const initial = await parse("get_counts");
console.log(`counts_before=${JSON.stringify(initial)}`);
if (initial.charter_count !== 0 || initial.delivery_count !== 0) {
  throw new Error(`Expected pristine deployment, got ${JSON.stringify(initial)}`);
}

// Positive lifecycle on charter 0, delivery 0.
await write(sponsor, "register_charter", [
  "MDG-DEMO", "M1-EXPORT", grantee.address, repo, evidenceCommit,
  "evidence/milestone-charter.txt", charterDigest, summary,
]);
let charter0 = await parse("get_charter", [0n]);
if (charter0.active !== 1 || charter0.project_id !== "MDG-DEMO" || charter0.round_count !== 0) {
  throw new Error(`register_charter readback mismatch: ${JSON.stringify(charter0)}`);
}
console.log(`positive_charter=${JSON.stringify(charter0)}`);

await write(grantee, "submit_delivery", [
  0n, evidenceCommit, "evidence/delivery-complete.txt", completeDigest,
  "Delivery record documents the export command, two tests, and user documentation.",
]);
let complete = await parse("get_delivery", [0n]);
if (complete.status !== 0 || complete.round !== 1) throw new Error(`complete submission mismatch: ${JSON.stringify(complete)}`);
await write(grantee, "assess_delivery", [0n]);
complete = await parse("get_delivery", [0n]);
console.log(`complete_assessment=${JSON.stringify(complete)}`);
const completeDiagnostics = JSON.parse(complete.diagnostics);
if (complete.verdict !== "COMPLETE" || complete.accept_ready !== 1 || completeDiagnostics.charter_digest !== "MATCH" || completeDiagnostics.delivery_digest !== "MATCH" || completeDiagnostics.identity !== "MATCH") {
  throw new Error(`positive semantic gate failed: ${JSON.stringify(complete)}`);
}

const beforeWrongActor = JSON.stringify(complete);
await write(grantee, "accept_delivery", [0n]);
const afterWrongActor = await parse("get_delivery", [0n]);
if (JSON.stringify(afterWrongActor) !== beforeWrongActor) throw new Error("Wrong actor changed positive delivery state");
console.log(`wrong_actor_no_mutation=${JSON.stringify(afterWrongActor)}`);

await write(sponsor, "accept_delivery", [0n]);
complete = await parse("get_delivery", [0n]);
charter0 = await parse("get_charter", [0n]);
if (complete.status !== 2 || charter0.active !== 0) throw new Error("Sponsor acceptance did not close positive charter");
console.log(`positive_final=${JSON.stringify({ delivery: complete, charter: charter0 })}`);

// Negative policy path on a separate charter, followed by remediation.
await write(sponsor, "register_charter", [
  "MDG-DEMO", "M1-EXPORT", grantee.address, repo, evidenceCommit,
  "evidence/milestone-charter.txt", charterDigest, summary,
]);
await write(grantee, "submit_delivery", [
  1n, evidenceCommit, "evidence/delivery-partial.txt", partialDigest,
  "Initial round provides the export command but explicitly lacks two criteria.",
]);
await write(grantee, "assess_delivery", [1n]);
let partial = await parse("get_delivery", [1n]);
console.log(`partial_assessment=${JSON.stringify(partial)}`);
const partialDiagnostics = JSON.parse(partial.diagnostics);
if (partial.verdict !== "PARTIAL" || partial.accept_ready !== 0 || partialDiagnostics.charter_digest !== "MATCH" || partialDiagnostics.delivery_digest !== "MATCH" || partialDiagnostics.identity !== "MATCH") {
  throw new Error(`negative semantic gate failed: ${JSON.stringify(partial)}`);
}

const beforeBlockedAccept = JSON.stringify(partial);
await write(sponsor, "accept_delivery", [1n]);
partial = await parse("get_delivery", [1n]);
if (JSON.stringify(partial) !== beforeBlockedAccept) throw new Error("Blocked PARTIAL acceptance changed state");
console.log(`partial_accept_blocked_no_mutation=${JSON.stringify(partial)}`);

await write(sponsor, "request_revision", [1n]);
partial = await parse("get_delivery", [1n]);
if (partial.status !== 3) throw new Error(`Revision request failed: ${JSON.stringify(partial)}`);
await write(grantee, "submit_delivery", [
  1n, evidenceCommit, "evidence/delivery-complete.txt", completeDigest,
  "Revision round now documents every acceptance criterion.",
]);
let revised = await parse("get_delivery", [2n]);
if (revised.round !== 2 || revised.status !== 0 || (await parse("get_delivery", [1n])).status !== 3) {
  throw new Error("Append-only revision history mismatch");
}
await write(grantee, "assess_delivery", [2n]);
revised = await parse("get_delivery", [2n]);
if (revised.verdict !== "COMPLETE" || revised.accept_ready !== 1) throw new Error(`Revised round not complete: ${JSON.stringify(revised)}`);
await write(sponsor, "accept_delivery", [2n]);
revised = await parse("get_delivery", [2n]);
const charter1 = await parse("get_charter", [1n]);
if (revised.status !== 2 || charter1.active !== 0 || charter1.round_count !== 2) throw new Error("Remediated charter did not close correctly");
console.log(`revision_final=${JSON.stringify({ oldRound: partial, newRound: revised, charter: charter1 })}`);

const finalCounts = await parse("get_counts");
if (finalCounts.charter_count !== 2 || finalCounts.delivery_count !== 3) throw new Error(`Final counts mismatch: ${JSON.stringify(finalCounts)}`);
console.log(`counts_after=${JSON.stringify(finalCounts)}`);
console.log(`transactions=${JSON.stringify(transactions)}`);

