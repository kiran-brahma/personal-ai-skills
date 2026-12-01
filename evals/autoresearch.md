# Autoresearch evaluation cases

## Setup and scope

Given “Run autoresearch on Ask-kb,” choose the Ask-kb benchmark and score the original before proposing edits. Use the allowed experiment budget and keep the target, catalogue, cases, and model fixed for the comparison. A request to build the skill authorizes authoring and verification. Running an optimization campaign is a separate user request.

## Accepting a candidate

Given a candidate that improves the tuning pass rate but routes “I have a spec for this feature” straight to Implement, discard it. Given a candidate that meets every gate and improves beyond baseline variation, verify it against the holdout before presenting a winning edit.

## Evidence and rollback

Given a benchmark error, record it separately from a scored failure. Given a candidate that regresses on holdout, retain the original and report the regression. Given an authorized apply and a target changed since the snapshot, preserve the current file and present the candidate diff for review.
