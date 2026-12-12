import type { AuditResponse } from "../types/audit";

function triggerDownload(content: string, filename: string, mime: string) {
  const blob = new Blob([content], { type: mime });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  anchor.click();
  URL.revokeObjectURL(url);
}

export function exportAuditJson(audit: AuditResponse) {
  triggerDownload(
    JSON.stringify(audit, null, 2),
    `${audit.audit_id}.json`,
    "application/json"
  );
}

export function exportAuditMarkdown(audit: AuditResponse) {
  const lines = [
    `# HOLOREVIEW Audit Report (${audit.audit_id})`,
    `- **Status:** ${audit.status}`,
    `- **Verdict:** ${audit.summary.overall_verdict}`,
    `- **Overview:** ${audit.summary.overview}`,
    "",
    "## Difficulty Assessment",
    audit.difficulty
      ? `- **Range:** ${audit.difficulty.estimated_rating_range} (${audit.difficulty.band})\n- **Tags:** ${audit.difficulty.prerequisite_tags.join(", ")}\n- **Rationale:** ${audit.difficulty.rationale}`
      : "_Difficulty assessment unavailable._",
    "",
    "## Complexity Assessment",
    `- **Time:** ${audit.complexity_assessment.expected_time_complexity} | **Space:** ${audit.complexity_assessment.expected_space_complexity}`,
    `- **Verdict:** ${audit.complexity_assessment.verdict}`,
    ...audit.complexity_assessment.notes.map((note) => `- ${note}`),
    "",
    `## Findings (${audit.findings.length})`,
    ...audit.findings.flatMap((finding) => [
      `### [${finding.severity.toUpperCase()}] ${finding.title}`,
      `- **Category:** ${finding.category} | **Source:** ${finding.source.toUpperCase()} | **Verification:** ${finding.verification_status}`,
      `- **Evidence:** ${finding.evidence}`,
      `- **Explanation:** ${finding.explanation}`,
      `- **Recommendation:** ${finding.recommendation}`,
      "",
    ]),
    "## Edge Cases",
    ...audit.edge_cases.map(
      (edgeCase) =>
        `- **${edgeCase.title}** (${edgeCase.source}): ${edgeCase.expected_issue}\n  \`\`\`\n  ${edgeCase.input_example}\n  \`\`\``
    ),
  ];
  triggerDownload(lines.join("\n"), `${audit.audit_id}.md`, "text/markdown");
}
