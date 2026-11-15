# Customer identity

Goal: recover real customer names that are not in `orders.customer`.

## Finding

- `orders.customer` contains real names for some stores, but blank or
  `Khách lẻ` for many.
- Simple “top customer by revenue” over `orders.customer` on 38 train
  questions: **0 correct**.
- Reasons: customer names live in a separate customer/debt/delivery sheet, or
  are replaced by `Khách lẻ`; joining by order id/customer code is needed.

## Status

No general identity layer was implemented. Top-customer family remains abstain.
Implementing it requires:
- detect customer name/phone columns in every table;
- join by order id or customer code;
- exclude `Khách lẻ` / blank;
- verify on the 148 train customer questions before gate.

Not safe to ship in the remaining window.
