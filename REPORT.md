# What should the shop change?

Based on 8,615 sales over 56 days. **The shop and its records are made up** for this project.

## Do these two things

1. **Move one person from weekend afternoons to weekend mornings.** From 9 am to 1 pm each worker handles 14 sales an hour. From 2 pm to 6 pm it's 2. Moving one person makes that 10 and 3, with the same hours paid.
2. **Make 9 fruit cups a day, not 15.** Half are thrown away, so they lose $22 a week. 9 would have been enough on every one of the 56 days, and would earn $78 a week. That is about $100 better each week, or $5,200 a year.

## Weekend mornings are short of people

![Sales per worker each weekend hour, highest at 11 am](charts/weekend.svg)

Three people work weekend afternoons, when it's quiet. Two work the morning rush.

## Fruit cups lose money

![Weekly profit for each product, with fruit cups below zero](charts/profit.svg)

| Product | Weekly profit before waste | Cost of waste | Weekly profit | Thrown away |
| --- | --- | --- | --- | --- |
| Coffee | $1,302 | $0 | $1,302 | 0% |
| Sandwich | $488 | $80 | $408 | 15% |
| Croissant | $405 | $40 | $365 | 16% |
| Muffin | $271 | $20 | $250 | 13% |
| Fruit cup | $107 | $130 | -$22 | 51% |

Food thrown away costs $270 a week in total, and fruit cups are 48% of that. Coffee is made to order, so none is wasted.

## What had to be fixed first

| Problem in the records | Rows |
| --- | --- |
| Dates in a second format | 1,335 |
| Prices with a dollar sign | 856 |
| Item names spelled differently | 494 |
| Missing prices (filled from the price list) | 85 |
| Sales entered twice (removed) | 66 |

Nothing was guessed silently. A name, date or receipt that can't be matched with confidence stops the program.

## What this can't tell you

- Records only show what sold. If a line was so long that people left, they aren't counted, so weekend mornings may be busier than they look.
- Eight weeks in September and October won't show summer or holidays.
- Profit here is price minus ingredients. It leaves out wages and rent.
