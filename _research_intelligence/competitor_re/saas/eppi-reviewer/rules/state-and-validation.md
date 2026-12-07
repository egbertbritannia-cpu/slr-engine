# Business Rules: State & Validation (EPPI-Reviewer)

### R-001 Separate User & Shareable Review Billing
- **Given** an EPPI-Reviewer account holder `[doc SRC-001]`
- **When** creating a single-user vs multi-user collaborative review
- **Then** unlimited single-user ("non-shareable") reviews are included in the `£10/mo` user fee, whereas any review with `>1` user requires a separate `£35/mo` shareable review subscription plus active `£10/mo` seats for every participant (`+20%` UK VAT) `[doc SRC-001]`.

### R-002 Read-Only Degradation on Subscription Expiration
- **Given** an expired user account or expired shareable review subscription `[doc SRC-001]`
- **When** the user logs into EPPI-Reviewer
- **Then** access is restricted to **read-only mode** (data retained, mutations blocked) while Account Manager remains accessible to extend access `[doc SRC-001]`.

### R-003 Invoice Minimum & Small-Invoice Surcharge
- **Given** a purchase via traditional invoice rather than the online shop `[doc SRC-001]`
- **When** issuing an invoice via `eppisupport@ucl.ac.uk`
- **Then** the minimum invoice amount is `£100`, and invoiced purchases under `£500` incur a `£25` administrative surcharge `[doc SRC-001]`.

### R-004 Radio-Button Sibling Mutual Exclusivity (V6.18.1.0)
- **Given** two or more radio-button codes sharing the same immediate parent code `[doc SRC-004]`
- **When** a coder ticks one radio-button code on an item
- **Then** any previously ticked sibling radio-button code under that parent is automatically unchecked (non-radio codes at the same level remain unaffected) `[doc SRC-004]`.

### R-005 Radio-Button Bulk-Assign Prohibition (V6.18.1.0)
- **Given** a radio-button code selected in items or search-results bulk actions `[doc SRC-004]`
- **When** a user triggers bulk assignment
- **Then** EPPI-Reviewer rejects bulk assignment with an explanatory notification (to prevent race/conflict auto-unassigns across multi-user coding), whereas **bulk un-assign** remains permitted `[doc SRC-004]`.

### R-006 Radio-Button Structural & Conversion Immutability (V6.18.1.0)
- **Given** an existing code or radio-button code in a coding tool `[doc SRC-004]`
- **When** editing code properties or hierarchy
- **Then** `Admin` coding tools CANNOT contain radio-button codes; existing non-radio codes CANNOT be converted into radio-button codes (only radio -> non-radio is allowed); and radio-button codes CANNOT be moved to a different immediate parent ancestor `[doc SRC-004]`.

### R-007 Confirmation Guard on Destructive Operations
- **Given** non-undoable or permanent-hide actions in the UI `[doc SRC-002]`
- **When** a user initiates deletion or destructive modification
- **Then** explicit "are you sure?" confirmation dialogs guard execution, and central daily backups provide paid recovery options `[doc SRC-002]`.
