// Test file to verify new node types are working
import { NodeCategory } from "./src/types/nodes";

// Test all new node categories
const testCategories: NodeCategory[] = [
  "event",
  "person", 
  "organization",
  "location",
  "financial_account",
  "digital_asset",
  "property",
  "document",
  "media_artifact",
  "case_docket",
  "contract",
  "sanction",
  "narrative_claim",
  "media_outlet",
  "campaign_operation",
  "alias_identity",
  "evidence_item",
  "pattern_signature"
];

console.log("✅ All node categories compiled successfully:", testCategories.length);

export { testCategories };