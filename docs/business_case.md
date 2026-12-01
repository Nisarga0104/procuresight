# Business case

## Fictional company context

A mid-sized automotive components manufacturer sources metals, bearings, electrical components, fasteners, plastics and packaging from a distributed supplier base. Procurement managers need visibility into purchasing spend and supplier delivery reliability. Material planners need a prioritised view of stock risk.

## Operational problem

Purchase-order information, receipt transactions and inventory snapshots are often reviewed in separate files. This makes it harder to identify overdue POs, compare supplier delivery performance consistently and see which materials may need replenishment.

## Project objective

Create a decision-support dashboard that consolidates the purchasing and inventory view and helps users prioritise exceptions for follow-up.

## Intended users

- Procurement manager: spend, supplier performance and purchasing exceptions.
- Buyer: overdue PO follow-up and supplier-level exception list.
- Material planner: low-stock and replenishment candidate review.
- Operations manager: high-level purchasing and inventory risk visibility.

## Decisions supported

1. Follow up with suppliers whose completed POs show weak on-time delivery.
2. Escalate open POs whose expected delivery dates have passed.
3. Review high-spend material categories and suppliers.
4. Investigate materials at or below safety stock.
5. Review potential excess stock before placing additional orders.

## Scope boundaries

This is an analytics prototype, not an ERP replacement or an automated purchasing system. It does not issue POs, calculate contractual penalties, forecast production demand, or account for MOQ, reserved stock, supplier capacity, freight, taxes or quality rejections. Users should validate exceptions with source systems before acting.
