# PCI DSS Scope Definition

**CDE (Cardholder Data Environment):** Components that store, process, or transmit PAN.

| In scope | Out of scope |
|----------|--------------|
| PAN tokenization endpoint | Application logs (truncated) |
| Vault transit FPE | General audit metadata |

**Segmentation:** NetworkPolicy default-deny; CDE namespace isolated.  
**ASV scans:** Quarterly via `asv_scans` table.  
**Requirements:** Mapped in `compliance_framework_mappings` with `framework=pci_dss`.
