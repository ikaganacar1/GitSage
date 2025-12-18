# Contract: Rich Table Display

**Feature**: 003-atomic-cli-integration
**Contract Type**: UI Component
**Purpose**: Define Rich library table formatting contract for split proposal display

---

## Table Configuration Contract

**Library**: `rich>=13.0.0`

**Initialization**:
```python
from rich.console import Console
from rich.table import Table

console = Console()
table = Table(
    title=None,  # No title - header info displayed separately
    box=box.ROUNDED,  # Rounded box borders
    show_header=True,
    header_style="bold cyan",
    border_style="blue",
    expand=False,  # Don't expand to full terminal width
    padding=(0, 1),  # Vertical=0, Horizontal=1
    collapse_padding=False
)
```

**Contract Requirements**:
- Decision 5 (research.md): Box borders, bold headers, right-aligned numbers
- SC-005: No text truncation in table display
- Must render correctly in 80-column terminal (minimum width support)

---

## Column Definitions Contract

### Column 1: Chunk Number

```python
table.add_column(
    "Chunk #",
    justify="center",
    style="bold",
    no_wrap=True,
    width=9
)
```

**Behavior**:
- Shows chunk_id as integer (1, 2, 3, etc.)
- First row of multi-file chunk: shows number
- Continuation rows: empty string ""
- Center-aligned for visual clarity
- Fixed width prevents layout shifts

---

### Column 2: Files

```python
table.add_column(
    "Files",
    justify="left",
    style=None,
    no_wrap=False,  # Allow wrapping for very long paths
    overflow="fold",  # Wrap long filenames
    max_width=50  # Reasonable limit for file paths
)
```

**Behavior**:
- Shows one file path per row
- Multi-file chunks: each file gets its own row
- First file row: all columns populated (chunk #, files, lines, description)
- Subsequent file rows: only Files column populated
- Long paths wrapped intelligently at path separators if possible

**Example Multi-File Chunk**:
```
│    2    │ src/services/auth.py         │    150 │ Authentication service │
│         │ src/services/user.py         │        │                        │
│         │ tests/test_auth.py           │        │                        │
```

---

### Column 3: Lines

```python
table.add_column(
    "Lines",
    justify="right",
    style=None,
    no_wrap=True,
    width=8
)
```

**Behavior**:
- Shows line_count as integer
- Right-aligned for number readability
- First row of chunk: shows total line count for chunk
- Continuation rows: empty string ""
- Fixed width for consistent alignment

---

### Column 4: Description

```python
table.add_column(
    "Description",
    justify="left",
    style=None,
    no_wrap=False,
    overflow="fold",
    max_width=40
)
```

**Behavior**:
- Shows chunk.description (human-readable purpose)
- First row of chunk: shows description
- Continuation rows: empty string ""
- Long descriptions wrapped at word boundaries
- Left-aligned for readability

---

## Row Population Contract

### Single-File Chunk

```python
table.add_row(
    str(chunk.chunk_id),  # Chunk #
    chunk.files[0],        # Files
    str(chunk.line_count), # Lines
    chunk.description      # Description
)
```

**Result**:
```
│    1    │ pyproject.toml               │    173 │ Configuration updates  │
```

---

### Multi-File Chunk

```python
# First file - all columns populated
table.add_row(
    str(chunk.chunk_id),     # Chunk #
    chunk.files[0],          # Files
    str(chunk.line_count),   # Lines
    chunk.description        # Description
)

# Subsequent files - only Files column
for file_path in chunk.files[1:]:
    table.add_row(
        "",          # Chunk # (empty)
        file_path,   # Files
        "",          # Lines (empty)
        ""           # Description (empty)
    )
```

**Result**:
```
│    2    │ src/api/auth.py              │    230 │ Authentication API     │
│         │ tests/test_auth.py           │        │                        │
│         │ tests/fixtures/auth.json     │        │                        │
```

---

### Chunk Separators

**Purpose**: Visual separation between chunks for clarity

**Implementation**:
```python
# After each chunk (except the last), add separator
if chunk_index < len(proposal.chunks) - 1:
    table.add_section()  # Rich table section separator
```

**Result**:
```
│    1    │ src/auth.py                  │    150 │ Authentication         │
├─────────┼──────────────────────────────┼────────┼────────────────────────┤
│    2    │ src/users.py                 │    200 │ User management        │
```

**Alternative** (if add_section() not available):
```python
table.add_row("", "", "", "", end_section=True)
```

---

## Header Display Contract

**Placement**: Above table, before rendering

**Format**:
```python
console.print("\n🔀 [bold]Large changeset detected[/bold]")
console.print(f"   Total: {analysis.total_files} files, {analysis.total_lines} lines")
console.print(f"   Reason: {analysis.threshold_reason}")
console.print("\n[bold]Proposed atomic commits:[/bold]\n")
```

**Output**:
```
🔀 Large changeset detected
   Total: 5 files, 723 lines
   Reason: 5 files, 723 lines (threshold: 500 lines or 3 files)

Proposed atomic commits:

[table rendered here]
```

**Contract Requirements**:
- FR-009: Display total files, total lines, threshold reason
- Decision 5 (research.md): Emoji indicators, clear structure
- Use Rich markup for bold text and colors

---

## Footer Display Contract

**Placement**: Below table, after rendering

**Format**:
```python
console.print(table)  # Render the table
console.print()  # Blank line
# Prompt handled by get_split_acceptance() function
```

**No inline prompt**: Prompt is separate function call to maintain separation of concerns

---

## Rendering Contract

**Complete Function**:
```python
def display_split_proposal(
    proposal: AtomicCommitProposal,
    analysis: DiffAnalysis
) -> None:
    """Display atomic commit proposal with Rich table."""
    from rich.console import Console
    from rich.table import Table
    from rich import box

    console = Console()

    # Header
    console.print("\n🔀 [bold]Large changeset detected[/bold]")
    console.print(f"   Total: {proposal.total_files} files, {proposal.total_lines} lines")
    console.print(f"   Reason: {analysis.threshold_reason}")
    console.print("\n[bold]Proposed atomic commits:[/bold]\n")

    # Table setup
    table = Table(
        box=box.ROUNDED,
        show_header=True,
        header_style="bold cyan",
        border_style="blue",
        expand=False,
        padding=(0, 1)
    )

    # Add columns
    table.add_column("Chunk #", justify="center", style="bold", width=9)
    table.add_column("Files", justify="left", max_width=50, overflow="fold")
    table.add_column("Lines", justify="right", width=8)
    table.add_column("Description", justify="left", max_width=40, overflow="fold")

    # Populate rows
    for chunk_index, chunk in enumerate(proposal.chunks):
        # First file row - all columns
        table.add_row(
            str(chunk.chunk_id),
            chunk.files[0],
            str(chunk.line_count),
            chunk.description
        )

        # Additional file rows - only Files column
        for file_path in chunk.files[1:]:
            table.add_row("", file_path, "", "")

        # Separator between chunks
        if chunk_index < len(proposal.chunks) - 1:
            table.add_section()

    # Render
    console.print(table)
    console.print()
```

**Contract Requirements**:
- FR-003: Table shows chunk number, files, line count, description
- Decision 5 (research.md): Box borders, bold headers, right-aligned numbers
- SC-005: No text truncation (use overflow="fold" for wrapping)

---

## Error Handling Contract

**Empty Chunks List**:
```python
if not proposal.chunks:
    console.print("[yellow]⚠️  No chunks to display (proposal empty)[/yellow]")
    return
```

**Single Chunk** (should not happen in atomic split, but handle gracefully):
```python
# Still display table, just with one chunk
# No special case needed - same rendering logic applies
```

**Very Long File Paths** (>50 chars):
- Rich handles wrapping with `overflow="fold"`
- Paths wrap at natural separators (/, _) when possible
- No action needed beyond column configuration

**Very Long Descriptions** (>40 chars):
- Rich handles wrapping with `overflow="fold"`
- Descriptions wrap at word boundaries
- Multi-line descriptions indent naturally in table cell

---

## Terminal Width Handling

**Minimum Width**: 80 columns (standard terminal)

**Total Column Widths**:
- Chunk #: 9 chars (fixed)
- Files: up to 50 chars (wraps if longer)
- Lines: 8 chars (fixed)
- Description: up to 40 chars (wraps if longer)
- Borders/padding: ~10 chars
- **Total**: ~117 chars max before wrapping

**Behavior in Narrow Terminals** (<80 cols):
- Rich automatically adjusts table width
- Files and Description columns shrink proportionally
- Overflow="fold" ensures content still visible via wrapping
- Chunk # and Lines columns maintain fixed width for readability

**Wide Terminals** (>120 cols):
- Table does NOT expand to fill width (`expand=False`)
- Maintains compact, readable format
- Left-aligned on terminal (Rich default)

---

## Testing Contract

**Visual Regression Tests**:
1. Single-file chunks display correctly (1 row per chunk)
2. Multi-file chunks display correctly (multiple rows per chunk with blank cells)
3. Chunk separators render between chunks
4. Header information displays above table
5. Long file paths wrap without truncation
6. Long descriptions wrap without truncation
7. Table renders correctly in 80-column terminal
8. Table renders correctly in 120-column terminal
9. Numeric alignment correct (lines right-aligned)
10. Text alignment correct (files/descriptions left-aligned, chunk # centered)

**Accessibility**:
- Color used for enhancement, not critical information
- Plain text fallback works in non-ANSI terminals
- Screen reader compatible (table structure semantic)
