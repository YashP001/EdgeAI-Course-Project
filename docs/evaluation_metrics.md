# Reading the evaluation scores

`score_scene.py` compares a saved run with its scene truth file. It reports
model detections and final door actions separately because a correctly
classified word can still be ignored while the door is asleep.

## Matching window

An event matches the closest unused truth event with the same label when its
detection time is between 0.5 seconds before and 2.5 seconds after the truth
time. Each truth event can match once. The scorer processes detections in time
order; it does not classify every mismatch as a model error because window
alignment, cooldown and door state also affect the final actions.

## Measures

- **Recall** is matched truth events divided by all truth events.
- **Precision** is matched detections divided by all detections.
- **Average delay** is the mean detection time minus matched truth time; it
  describes matched events only.
- **False wakes per streamed hour** scales false `visitor` actions by the
  captured duration. One false wake in a five-minute scene is 12 per streamed
  hour; it is not a forecast of household daily performance.

There are only a few dozen actions per scene, so one action can move a score by
several percentage points. Compare baseline and final runs on the same day,
and inspect `missed_list` and `false_list` alongside aggregate values. Invalid
transport runs are not algorithm scores and should not be compared.
