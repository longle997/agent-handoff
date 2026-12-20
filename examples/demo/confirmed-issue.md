## Intent

Help travelers find today’s activities quickly without scrolling through the entire itinerary.

## Spec

- Show “Hôm nay” beside today’s date using the trip’s time zone.
- Hide the label when today falls outside the trip.
- Preserve the selected day, existing navigation and mobile layout.

## Plan

1. Reuse the itinerary’s day comparison logic.
2. Add the label to the existing day picker.
3. Test midnight boundaries and inspect narrow phone and desktop layouts.
