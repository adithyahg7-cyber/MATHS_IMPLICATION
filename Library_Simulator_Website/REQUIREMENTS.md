# Software Requirements Specification (SRS)
## Library Fine & Book Recommendation Simulator (Discrete Mathematics)

### 1. Project Overview & Tech Stack
The **Library Fine & Book Recommendation Simulator** is a full-stack web application that models core **Discrete Mathematics** concepts—**Propositional & Predicate Logic**, **Set Theory**, and **Relations & Functions**—to manage book issue/return records, calculate overdue fines, recommend books, and validate library assignment rules.

- **Backend:** Python 3.9+, Flask (`app.py`), SQLite3 (`library.db`)
- **Frontend:** HTML5 (Jinja2 templates), CSS3 (`static/style.css`), Vanilla JavaScript (`static/app.js`)

---

### 2. Core Functional Requirements (Mapped to Discrete Mathematics)

#### Module A: Overdue Fine Calculation Engine (`fines.html`)
- **Requirement:** Given a list of book issue and return records, automatically compute overdue fines using formal **Propositional & Predicate Logic** rules.
- **Discrete Math Implementation:**
  - Define boolean predicates for each issue record $r$:
    - $O(r)$: Book is overdue ($\text{Borrowed Days} > 14$, where borrowed days are calculated from `issue_date` to `return_date` or current date).
    - $R(r)$: Book is currently unreturned (`return_date` is null/blank).
  - Conditional logical rule ($p \rightarrow q$):
    - $\neg O(r) \rightarrow \text{Fine} = ₹0$
    - $O(r) \rightarrow \text{Fine} = (\text{Borrowed Days} - 14) \times ₹5$
  - Display the boolean evaluation ($O(r)$ truth value), overdue days, and calculated fine for every record.

#### Module B: Genre Analysis & Book Recommendation (`recommendations.html`)
- **Requirement:** Find common genres between students and generate personalized book recommendations using **Set Operations**.
- **Discrete Math Implementation:**
  - Represent each student's preferred genres as a finite set ($A$ for Student 1, $B$ for Student 2) within the universal set of library genres $U$.
  - **Intersection ($A \cap B$):** Find common genres shared between two selected students.
  - **Union ($A \cup B$):** Combine all unique genres across both students.
  - **Set Difference ($A \setminus B$ and $B \setminus A$):** Identify genres unique to each student to suggest unexplored categories.
  - **Book Filtering:** Recommend catalogue titles whose genre belongs to $A \cap B$ (or $B \setminus A$ for discovery) and are not currently issued by the target student.

#### Module C: Mapping & Function Validator (`math_lab.html`)
- **Requirement:** Verify whether the mapping $f: \text{Students} \rightarrow \text{Currently Issued Books}$ forms a mathematically valid function.
- **Discrete Math Implementation:**
  - **Domain ($X$):** Set of all registered students (`students` table).
  - **Codomain ($Y$):** Set of all library books (`books` table).
  - **Active Relation ($R \subseteq X \times Y$):** Pairs $(s, b)$ where student $s$ currently holds book $b$ (`return_date IS NULL`).
  - **Function Axioms Checked:**
    1. **Left-Total:** Every student $x \in X$ must have at least one currently issued book. (Fails if any student has $0$ active books).
    2. **Right-Unique:** Every student $x \in X$ must map to at most one currently issued book. (Fails if any student holds $\ge 2$ active books simultaneously).
  - **Diagnostic Output:** Explicitly report **VALID FUNCTION** or **NOT A FUNCTION**, listing any violating students (e.g., students with $0$ books or $>1$ books).

---

### 3. Page-by-Page UI & Route Requirements

| Template File | Route | Functional & UI Requirements |
| :--- | :--- | :--- |
| `base.html` | *(Layout)* | Shared navigation bar, consistent green theme (`style.css`), and flash message alerts. |
| `dashboard.html` | `/` | Summary metrics (students, books, active issues, total fines), live Function Validity status, and **Reset demo data** action. |
| `books.html` | `/books` | Display book catalogue (Codomain $Y$) with copy availability and form to add new books. |
| `students.html` | `/students` | Display registered students (Domain $X$) and their genre sets; form to add students. |
| `records.html` | `/records` | Issue new books, mark active issues as returned, and view complete issue/return history. |
| `fines.html` | `/fines` | Propositional logic breakdown showing loan period ($14$ days), overdue days, and ₹5/day fine calculation. |
| `recommendations.html` | `/recommendations` | Select two students to compute $A \cap B$, $A \cup B$, $A \setminus B$, $B \setminus A$, and matching book recommendations. |
| `math_lab.html` | `/math-lab` | Step-by-step verification of whether `Student → Currently Issued Book` is a valid function. |

---

### 4. Non-Functional Requirements
1. **Transparency:** Every mathematical calculation must display the underlying discrete math expression ($\cap$, $\cup$, $\setminus$, $p \rightarrow q$, Domain/Codomain mapping) alongside the output.
2. **Real-Time Consistency:** Issuing or returning books immediately updates copy counts, fine calculations, and the function validity check.
3. **Self-Contained Setup:** Runs locally via SQLite (`library.db`) with pre-seeded demo data (`S01`–`S04`, `B101`–`B108`) and zero external API dependencies.


---

### 5. Extended Discrete Mathematics Modules (added)

| Module | Route | Topics covered |
| :--- | :--- | :--- |
| Logic lab | `/logic-lab` | Truth tables for p = O(r), q = R(r); p → q ≡ ¬p ∨ q; custom equivalence checker (De Morgan etc.); quantifiers ∀, ∃, ∃! evaluated on live records; proof by induction that fine(n) = 5n |
| Sets lab | `/sets-lab` | Venn diagram, cardinality, inclusion–exclusion, symmetric difference, complement, subset/disjoint tests, Jaccard similarity, power set, Cartesian product |
| Relations & functions | `/relations-lab` | "Shares a genre" relation: matrix, reflexive/symmetric/antisymmetric/transitive, equivalence/partial order; inverse relation; injective/surjective/bijective tests; composition g∘f (Student → Book → Genre) |
| Graphs & counting | `/graph-lab` | Bipartite student–book graph, degrees, handshake lemma, adjacency matrix, connected components; C(n,k), P(n,k), nᵏ, n!; pigeonhole principle |

Branding: Chanakya University logo (`static/img/chanakya-logo.png`) and library background (`static/img/library-bg.jpg`, Devanahalli, Bengaluru).
