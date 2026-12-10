# Security and data handling

- Risk analysis uses fields already stored on the Odoo vendor bill.
- The MVP makes no external API calls and transmits no accounting data.
- Findings are advisory and do not perform payment or posting actions.
- Access to the bill and its risk findings follows Odoo's existing account.move access rules.
- Review access groups and multi-company behavior before production deployment.

Report security concerns privately to the repository maintainer rather than publishing sensitive invoice data in an issue.
