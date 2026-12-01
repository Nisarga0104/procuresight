# Interview walkthrough

## 60-second project explanation

"ProcureSight is a procurement and inventory analytics case study for a fictional automotive components manufacturer. I created a relational dataset covering suppliers, materials, purchase orders, PO lines, goods receipts and an inventory snapshot. I used SQL-style joins and aggregations and built an interactive dashboard to monitor procurement spend, supplier on-time delivery, overdue POs and inventory risk. The goal is to turn separate transaction records into an exception-focused view that helps buyers and planners decide what needs attention first. The data is synthetic, so this demonstrates my analytical approach rather than real manufacturing experience."

## Questions you should be able to answer

1. Why did you model PO headers and PO lines separately?
2. Why can one PO line have multiple goods receipts?
3. How do you calculate PO completion when partial receipts exist?
4. Why is on-time delivery measured only on fully received POs?
5. What is the difference between reorder point and safety stock?
6. Why is on-hand + open PO quantity only a simplified projected-stock measure?
7. What additional data would improve replenishment recommendations?
8. What would you do if a supplier has a low on-time rate but is strategically important?
9. How would you investigate a sudden increase in procurement spend?
10. What checks would you run before trusting a dashboard?

## Strong answer: next data needed

To improve planning, request forecast demand, production schedule, reservations, supplier lead-time history, MOQ, order multiples, supplier capacity, open PO promised-date changes, goods-receipt quality outcomes and stockout history.

## Be transparent

- The data is synthetic.
- The project is a self-directed portfolio case study.
- It does not demonstrate SAP or other ERP implementation experience.
- It does not prove actual cost savings or improved supplier performance.
- Explain only the tools and logic you have personally reviewed and can reproduce.
