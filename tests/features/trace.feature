Feature: Zipf-skewed synthetic trace generation

  Scenario: a trace has the requested number of requests
    Given a trace of 100 requests over 10 templates with skew 1.1 and seed 0
    Then the trace has 100 requests

  Scenario: the same seed reproduces the same trace
    Given a trace of 100 requests over 10 templates with skew 1.1 and seed 0
    And another trace of 100 requests over 10 templates with skew 1.1 and seed 0
    Then the two traces are identical

  Scenario: different seeds produce different traces
    Given a trace of 100 requests over 10 templates with skew 1.1 and seed 0
    And another trace of 100 requests over 10 templates with skew 1.1 and seed 1
    Then the two traces differ

  Scenario: every request is a token tuple tagged with an integer id
    Given a trace of 100 requests over 10 templates with skew 1.1 and seed 0
    Then every request pairs a token tuple with an integer id
    And the request ids count up from zero

  Scenario: popularity is Zipf-skewed
    Given a trace of 100 requests over 10 templates with skew 1.1 and seed 0
    Then the most popular prefix appears at least twice as often as the rarest
