# Saturday Bread

Maggie bakes bread to order at the village bakery. Customers ring during the week and she
types each order into the laptop in the back room. On Friday night she prints the bake
sheet, which says how many of each loaf to bake for Saturday.

    python3 orders.py add "Mrs Patel" sourdough 2
    python3 orders.py list
    python3 orders.py cancel 4
    python3 orders.py sheet

The next release depends on one thing: cancelled orders are left off the bake sheet, so no
bread is baked that nobody is coming for.
