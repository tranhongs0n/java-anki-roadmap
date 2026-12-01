# Bee Academy -> Logistics deck blueprint

Source: 14 PDFs in `C:/Users/OF1VNHAN/Downloads/OneDrive_2026-11-30/Bee Academy`
(3 slide decks, 3 learner handouts, 8 one-page full-service process charts).
`extract.py` writes local `raw/*.txt` with PDF page markers; raw text is not committed.

## Decisions
- Keep the single existing `Logistics` root. No parallel Bee tree.
- Language Vietnamese, model `Logistics Basic` (Front/Back/Source/LogisticsHash/Section),
  matching the 1,387 pre-existing textbook cards. `LogisticsHash` is md5 of the Front for
  new cards; the old opaque hashes are left untouched.
- Placement: P01 -> VNM 00 Tong quan; P02 cost -> VNM 11 Chi phi; P02 Incoterms/documents
  -> VNM 08 Dau ra; P03 organisation -> VNM 14 Bo may QT; P03 operations -> VNM 06 Tac nghiep.
  The eight process charts have no home in the textbook tree, so four sibling leaves were
  created under the same root: QT FCL, QT LCL, QT Air, QT Dong bo.
- Tags: `logistics::bee`, `book::bee-academy`, `module::P01|P02|P03|QTxx-NN`, so a filtered
  deck can pull Bee material across topic decks.
- Source is a PDF citation with the PDF page, not a printed folio. Every card carries 1-2
  verification tokens checked literally against `raw/*.txt` before writing.
- Exercises, answer keys, closing slides and the handout lookup tables were not carded: they
  are pedagogy/reference, not testable facts. The handouts yielded 0 cards for that reason.
- Push via AnkiConnect with live-collection dedupe; all decks share config 1795083138535 (9999 new/day).

## Coverage
137 cards from 11 of the 14 PDFs. Per file: P01 62, P02 cost 9, P02 Incoterms/docs 11,
P03 org 9, P03 ops 6, QT FCL 10, QT LCL 10, QT Air 10, QT road 10.
Total tree: 1,524 notes. Volume follows distinct facts, not a quota.

## Regenerate
    python <pip-python> extract.py "<folder>" "<workdir>"
    python push.py

## Study order

`focus.py` suspends the textbook cards and unlocks one Bee module at a time; card scheduling
is preserved and `restore` returns every card to its original state.

    python focus.py start P01   # already active: 17 cards
    python focus.py next        # P02 (20), P03 (15), QT (40), then all (92)
    python focus.py status
    python focus.py restore     # put the 1,387 textbook cards back

## Dedicated deck

All 92 Bee cards now live under `Logistics::Bee Academy` (P01/P02/P03 + four QT mode
decks). `dedicated.py move` snapshots the original VNM placement and uses `changeDeck`, which
preserves scheduling and suspended state; `dedicated.py restore` puts every card back. Batch
JSON `deck` fields point at the new decks so re-pushes stay there. The empty old `Logistics::QT *`
leaves were removed.

## Visual style

All 1,479 Logistics cards (1,142 `Logistics Basic`, 337 `Logistics Cloze`) use the CSS and
template structure of the Java models via `apply_style.py`. Field lists are unchanged — no
Extra/Example were added — so note identity and review history are untouched. Original
CSS/templates are snapshotted in `out/model-style-backup.json`.

## Abbreviations

Every acronym on a Bee card carries its full English expansion in the Back, e.g. `VGM (Verified
Gross Mass)`, `CFS (Container Freight Station)`, `DEM (Demurrage)`. Keep that convention when
adding cards.

## P02 full-source sweep

`cards/p02-incoterms-full.json` adds 87 atomic cards from all substantive slides of
`Bee_Academy_P02_Incoterms_chi_phi_chung_tu_120p.pdf` (30 pages). Skipped: title, section
dividers, agenda/objective, exercise instructions, review and closing slides — those are
pedagogy, not testable facts. Every card carries a literal token verified against its cited
page; fronts were swept against the live `Logistics` collection (0 duplicates). Source
citations use `Bee Academy — slide N (PDF tr.N)`; no `P02` label is written into a prompt.
Coverage by page: 2 (products), 6-7 (scope, citation), 9-12 (groups, 11 conditions,
freight terms), 14 (practice corrections), 16-18 (cost stages, surcharges, allocation),
20-22 (documents, B/L, reconciliation), 24-25 (five document errors and consequences),
26-27 (role usage, error behaviours).

## Incoterms study order

`incoterms_study_order.py status` shows the six leaves under `Logistics::Bee Academy::Incoterms`:
00 Tổng quan → 01 Cách đọc & phân nhóm → 02 EXW FCA FAS FOB → 03 CFR CIF CPT CIP →
04 DAP DPU DDP → 05 CIF & DDP chuyên sâu. The parent and all leaves share preset
`Incoterms Sequential` (new-card gather by deck, no shuffle) so studying the parent
walks the leaves in that order. Batch JSON lives in `cards/orderNN-*.json` with the
matching leaf as `deck`, so a re-push cannot undo the placement.
`python incoterms_study_order.py restore` moves every card back to the parent;
`incoterms-order-state.json` records the original leaf and scheduling position.

`00 Tên viết tắt` (11 cards, `order00-ten-viet-tat.json`) maps each Incoterms
code to its full official English name; it sorts before `00 Tổng quan` so a new
learner meets the names first. Full names verified against the ICC Incoterms 2020 wallchart.

## Chứng từ study order

`Logistics::Bee Academy::Chứng từ` holds 33 P02 document cards in five numbered leaves:
00 Tổng quan chứng từ → 01 Vận đơn & AWB → 02 Đối chiếu 5 thông tin →
03 Lỗi sai lệch & hệ quả → 04 Vai trò & lỗi trọng yếu. They share the sequential
preset with the Incoterms tree; batch JSON lives in `cards/ctNN-*.json`.
`python chung_tu_restore.py restore` returns every card to P02.

## Chi phí theo chặng study order

`Logistics::Bee Academy::Chi phí theo chặng` holds the 46 cards of P02 slides 15-18 plus the
handout's cost tables (tr.3, 5), in five leaves ordered easy → hard:
00 Tổng quan (5) → 01 Khoản phí theo chặng (15) → 02 Phụ phí & phát sinh (15) →
03 Ai thu mỗi chặng (4) → 04 Phân chia theo Incoterms (7).
Batch JSON `cards/cpNN.json`; `chi-phi-order.json` is the intended per-leaf sequence.

The leaf decks carry their own preset `Chi phi theo chang Sequential` (cloned from
`Incoterms Sequential`: gather by deck, no shuffle) — `push.py`'s config-sync skip tuple
names this root, so a bulk push will not reset it.

Positions are set by `chi_phi_order.py apply`, which posts to the JSON-RPC endpoint
`/api/v1` with `scheduling.repositionNewCards`. AnkiConnect v6 has no `reposition` action,
`setSpecificValueOfCard` refuses `due` as protected state, and `forgetCards` rewrites
positions to note-id order — none of them can sequence a deck. `chi_phi_order.py verify`
asserts every leaf is contiguous (1..5, 6..20, 21..35, 36..39, 40..46).

`python chi_phi_restore.py snapshot|status|restore` records and reverses each card's leaf.

## P03 Vận hành lô xuất study order

`Logistics::Bee Academy::P03 Vận hành lô xuất` holds 72 cards covering all of P03 (29 slides
+ the 6-page handout) in five leaves ordered easy → hard:
00 Tổng quan (3) → 01 Mô hình & Bee (13) → 02 Bộ phận & bàn giao (9) →
03 Lô xuất FCL 8 bước (20) → 04 Phối hợp & sự cố (27).
Batch JSON `cards/p03vNN.json`; `p03-order.json` is the intended per-leaf sequence.
Preset `P03 Van hanh Sequential` (cloned from the Chi phí tree), also in `push.py`'s skip tuple.

The former flat `P03 Vận hành công ty` deck (15 cards) was merged in and deleted: 11 cards were
moved with `changeDeck` (scheduling preserved), 4 "who does step N" cards were deleted as
superseded by the 8-step cards only after confirming `reps == 0`, and their consequences were
folded into the surviving step cards plus new cards for the 5 control points and the D-day marks.

`scheduling.repositionNewCards` rejects suspended cards ("Repositioning requires active new
cards"), so `p03_order.py apply` lifts suspension on the 11 suspended legacy cards, positions
1..72, then re-suspends exactly those ids (`p03-suspended.json`). `p03_order.py verify` asserts
contiguous ranges 1..3, 4..16, 17..25, 26..45, 46..72.
`python p03_restore.py snapshot|status|restore` records and reverses each card's leaf.

## P01 Nền tảng lô hàng study order

`Logistics::Bee Academy::P01 Nền tảng lô hàng` holds 110 cards covering all of P01 (29 slides
+ the 6-page handout) in seven leaves ordered easy → hard:
00 Tổng quan (9) → 01 Bốn dòng chảy & các bên (16) → 02 Năm phương thức vận tải (13) →
03 Container & thiết bị (24) → 04 Loại xe vận chuyển (16, 6 with images) →
05 Hạ tầng logistics (16) → 06 Case & vai trò (16).
Batch JSON `cards/p01vNN.json`; `p01-order.json` is the intended per-leaf sequence.
Preset `P01 Nen tang Sequential`, also in `push.py`'s skip tuple.

The former flat `P01 Nền tảng` deck (69 cards) was retired: 59 cards were moved to their leaf
by the slide each card cites (`BYSLIDE` map in the move script), 10 duplicates of new cards were
deleted first, and `p01-overview.json` / `p01-vehicle-types.json` were folded into the leaf
batches. Only reviewed cards carry `type != 0` — 44 new cards got positions 1..44, so
`p01_order.py verify` asserts the new-card ladder rather than a full leaf sequence. Reviewed
cards (up to 13 reps on some) keep their due and interleave behind the new ones.

Two identity lessons from this tree: image cards share one Front ("Đây là xe gì?") and must keep
their **explicit** legacy hashes in the batch, or a re-push treats them as new; and any card whose
`LogisticsHash` was hand-edited in the collection must be re-keyed from its Front before pushing,
or `addNotes` reports a duplicate the repo cannot see.
`python p01_restore.py snapshot|status|restore` records and reverses each card's leaf.
