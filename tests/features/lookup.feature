Feature: Longest-prefix lookup with ancestor fallback

  Scenario: empty cache returns no match
    Given an empty radix cache
    Then a lookup of "1,2,3" matches length 0 with no block

  Scenario: exact lookup returns full length and block
    Given an empty radix cache
    When I insert sequence "1,2,3" with block 10
    Then a lookup of "1,2,3" matches length 3 with block 10

  Scenario: a longer query matches up to the leaf
    Given an empty radix cache
    When I insert sequence "1,2,3" with block 10
    Then a lookup of "1,2,3,4,5" matches length 3 with block 10

  Scenario: a shorter query matches a prefix of the edge with no block
    Given an empty radix cache
    When I insert sequence "1,2,3" with block 10
    Then a lookup of "1,2" matches length 2 with no block

  Scenario: a disjoint query returns zero
    Given an empty radix cache
    When I insert sequence "1,2,3" with block 10
    Then a lookup of "9,9,9" matches length 0 with no block

  Scenario: lookup descends through an internal node
    Given an empty radix cache
    When I insert sequence "1,2,3" with block 10
    And I insert sequence "1,2,7,8" with block 20
    Then a lookup of "1,2,7,8" matches length 4 with block 20

  Scenario: lookup falls back to an ancestor block pointer
    Given an empty radix cache
    When I insert sequence "1,2,3" with block 10
    And I insert sequence "1,2,7,8" with block 20
    Then a lookup of "1,2,3,99" matches length 3 with block 10
