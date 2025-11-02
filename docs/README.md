# Documentation Directory

This directory contains the documentation-ready Markdown files converted from the original .docx specifications, along with supporting documentation for requirements management.

## Contents

### Converted Specifications

- **[srs-foundation.md](./srs-foundation.md)** - CRM Requirements (Foundational Spec)
- **[srs-accounting-v1.md](./srs-accounting-v1.md)** - Accounting Module Version 1
- **[srs-crm-accounting-v2.md](./srs-crm-accounting-v2.md)** - Integrated CRM-Accounting SaaS Version 2
- **[mvp.md](./mvp.md)** - Minimum Viable Product scope

### Summary Skeletons

The `summaries/` directory contains structured summary templates for each specification document. These templates are placeholders designed to be filled in with key information from the full specifications:

- **[summaries/srs-foundation.summary.md](./summaries/srs-foundation.summary.md)**
- **[summaries/srs-accounting-v1.summary.md](./summaries/srs-accounting-v1.summary.md)**
- **[summaries/srs-crm-accounting-v2.summary.md](./summaries/srs-crm-accounting-v2.summary.md)**
- **[summaries/mvp.summary.md](./summaries/mvp.summary.md)**

Each summary includes sections for:
- Executive summary
- Scope
- Stakeholders
- Key use cases / user journeys
- Functional requirements
- Non-functional requirements
- Data model notes
- Integrations / external systems
- Assumptions
- Constraints

### Cross-Document Analysis

- **[reconciliation.md](./reconciliation.md)** - Provides a structured methodology and comparison matrix for reconciling differences, overlaps, conflicts, and gaps across all four specification documents.

### Requirements Backlog

- **[backlog.md](./backlog.md)** - Product backlog skeleton with epics, features, and user stories. Includes INVEST-formatted user story templates and traceability guidelines to link requirements back to source documents.

## Conversion Process

The .docx files were converted to Markdown using the Python script located at `../scripts/extract_docx_to_md.py`. The script:

- Preserves document structure (headings, paragraphs, lists)
- Converts tables to GitHub-flavored Markdown tables
- Notes locations where images were present in the original documents
- Maintains formatting and hierarchy

To re-run the conversion (if needed):
```bash
cd /path/to/repository
python3 scripts/extract_docx_to_md.py
```

## Next Steps

### For Summary Documents
1. Review each full specification document
2. Extract key information for each summary section
3. Fill in the placeholders in the summary files
4. Ensure summaries are concise yet comprehensive

### For Reconciliation
1. Follow the step-by-step methodology in `reconciliation.md`
2. Fill in the comparison matrix with findings from each document
3. Document overlaps, conflicts, and gaps
4. Create action items to address identified issues
5. Consider creating a consolidated requirements document if needed

### For Backlog
1. Break down the specifications into epics and features
2. Create INVEST-compliant user stories for each feature
3. Define clear acceptance criteria for each story
4. Maintain traceability by linking stories to source documents
5. Prioritize stories based on business value and MVP scope
6. Estimate effort using story points

## Traceability

All requirements artifacts (user stories, features, epics) should maintain traceability to the source specification documents. Use the provided templates and guidelines in the backlog document to ensure proper linking and references.

## Document Maintenance

- Update documentation when specifications change
- Keep summaries synchronized with full specifications
- Review and update the reconciliation analysis periodically
- Maintain backlog hygiene through regular refinement sessions
- Version control all changes using git commits

## Questions or Issues?

For questions about the documentation structure or conversion process, please open an issue in the repository.
