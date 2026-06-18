Feature: Prefix-cache benchmark over a Zipf trace

  Scenario: a bench result reports a valid hit rate and match ratio
    Given a bench run with 200 requests skew 1.1 capacity 8 seed 0
    Then the hit rate is between 0 and 1
    And the match ratio is between 0 and 1

  Scenario: higher skew yields a higher hit rate at equal capacity
    Given a bench run with 200 requests skew 0.8 capacity 8 seed 0
    And another bench run with 200 requests skew 1.5 capacity 8 seed 0
    Then the second run has a higher hit rate than the first

  Scenario: more capacity never lowers the hit rate at equal skew
    Given a bench run with 200 requests skew 1.1 capacity 4 seed 0
    And another bench run with 200 requests skew 1.1 capacity 64 seed 0
    Then the second hit rate is at least the first
