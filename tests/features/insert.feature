Feature: Radix-tree insert with node splitting

  Scenario: a fresh cache holds no blocks
    Given an empty radix cache
    Then the cache holds 0 blocks

  Scenario: inserting one sequence creates one block
    Given an empty radix cache
    When I insert sequence "1,2,3" with block 0
    Then the cache holds 1 blocks
    And token 1 is a child of the root

  Scenario: distinct prefixes branch at the root
    Given an empty radix cache
    When I insert sequence "1,2,3" with block 0
    And I insert sequence "4,5" with block 1
    Then the cache holds 2 blocks
    And token 4 is a child of the root

  Scenario: re-inserting the same sequence overwrites without a new node
    Given an empty radix cache
    When I insert sequence "1,2,3" with block 0
    And I insert sequence "1,2,3" with block 99
    Then the cache holds 1 blocks
    And a lookup of "1,2,3" matches length 3 with block 99

  Scenario: a partially overlapping sequence splits the shared prefix
    Given an empty radix cache
    When I insert sequence "1,2,3" with block 0
    And I insert sequence "1,2,4" with block 2
    Then the cache holds 2 blocks
    And the root child for token 1 has edge "1,2"
    And the root child for token 1 holds no block
    And the root child for token 1 has child tokens "3,4"

  Scenario: extending an existing sequence adds a child without splitting
    Given an empty radix cache
    When I insert sequence "1,2,3" with block 0
    And I insert sequence "1,2,3,7" with block 3
    Then the cache holds 2 blocks
    And a lookup of "1,2,3,7" matches length 4 with block 3
