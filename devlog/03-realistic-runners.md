# What does a realistic runner look like?

*30 Nov 2026*

The sampler makes up the runners that the model trains and gets tested on. Nothing is scored against the sampler's ranges, but they decide what the model ever gets to see, so they need to be believable.

## How many miles a week

I started with a simple idea: beginners run 0 to 9 miles a week, intermediates 10 to 30, advanced 30 and up. It fell apart in three ways.

Beginner plans assume you already run. Higdon's novice half marathon plan says you should be able to run 3 miles three or four times a week, so 9 to 12 miles. Before a marathon plan he wants 15 to 25. Someone at 0 can't even be scored, because one rule says week 1 has to be close to your current mileage and another says every week needs a long run.

If the bands don't overlap, experience becomes pointless. When 0 to 9 always means beginner, you can read the experience level straight off the mileage. Real runners overlap. An experienced runner coming back from time off could easily be at 15 miles a week.

And a beginner going for a half is in a different place than a beginner going for a marathon, so the ranges are now set per race.

When I checked the simple bands against the rules, at least a quarter of the beginner marathoners couldn't get to their peak mileage in the weeks they had without breaking the build-up rules.

## Days per week

Mileage and days can't be picked separately. The first sampler could hand you a beginner doing 25 miles a week on 3 days, which is over 8 miles every single run.

My first fix was a flat cap on miles per day. Too blunt. If you run fewer days, your runs really are longer, so the per-day cap should come down as days go up. But that doesn't keep going. I thought for a bit that someone running one day a week should get a much higher cap, and that's wrong: what gets people hurt is the single long session, so you can't make up for missing days with longer and longer runs. The sampler stops at 3 days because I couldn't find a published plan with fewer.

It's also only a problem in one direction. Lots of miles on few days is unrealistic. Few miles with lots of free days is just a normal person.

## Any experience level, any number of days

At first beginners could only have 3 to 5 days and advanced runners 5 or 6. Nobody had checked that, and the published plans say otherwise: Hansons' beginner plan is 6 days a week, FIRST is 3. It also meant the model could never work out which of the two actually drives peak mileage, because they always moved together.

So now everyone can draw 3 to 6 days.

## Where it ended up

| Experience | Weekly miles (half) | Weekly miles (marathon) | Max weekly miles on 3 / 4 / 5 / 6 days |
|---|---|---|---|
| Beginner | 9 to 18 | 15 to 25 | 21 / 24 / 25 / 25 |
| Intermediate | 14 to 30 | 20 to 40 | 27 / 32 / 37 / 40 |
| Advanced | 28 to 50 | 30 to 60 | 33 / 42 / 50 / 60 |

That works out to 2,036 different runners. I sampled 20,000 and every one could reach its peak mileage floor under the build-up rules.

The beginner minimums come from what Higdon says you need before starting. The rest of the widths and the caps are my judgment.

## Something I still need to fix

Two thousand runners isn't many. If I hold out a random handful for testing, each one will have a near twin in training (21 miles a week versus 22), and "runners it never saw" would be a stretch. I need to hold out whole groups instead, like every runner with a particular number of weeks to their race.
