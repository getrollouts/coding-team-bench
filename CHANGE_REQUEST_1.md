# Change request 1 from the board

The board decided a change. It is now part of CLIENT_SPEC.md (below), and the acceptance data in acceptance/ were replaced by new data sets that include the change.

## 15. Change request 1: passive members

The general assembly introduced a new membership status. From now on:

- **R-24 Passive members.** `status` may also be `passive`. A passive member supports the club but does not take part in training.
  R-20 is extended: after the check for `honorary`, a member whose status on that day is `passive` has the class `passive`,
  regardless of age. `config.json` contains `"passive"` in `fees` (the annual fee of the class).
- F-10 may contain the class `passive`. F-70 `members_by_class` contains the key `passive`.
- Status changes to and from `passive` follow R-10 and R-21 like every other status change.
