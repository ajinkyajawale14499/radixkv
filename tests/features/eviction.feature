Feature: LRU leaf-only eviction

  Scenario: an empty cache evicts nothing
    Given an empty radix cache
    Then evicting one returns false

  Scenario: eviction removes the least-recently-used leaf first
    Given an empty radix cache
    When I insert sequence "1,1" with block 1
    And I wait a tick
    And I insert sequence "2,2" with block 2
    And I wait a tick
    And I insert sequence "3,3" with block 3
    Then the cache holds 3 blocks
    When I evict one
    Then the eviction succeeded
    And the cache holds 2 blocks
    And token 1 is not a child of the root

  Scenario: a lookup refreshes recency and changes eviction order
    Given an empty radix cache
    When I insert sequence "1,1" with block 1
    And I wait a tick
    And I insert sequence "2,2" with block 2
    And I wait a tick
    And I insert sequence "3,3" with block 3
    And I evict one
    And I wait a tick
    And I look up sequence "2,2"
    And I wait a tick
    And I evict one
    Then the eviction succeeded
    And token 3 is not a child of the root

  Scenario: an internal node with children is never evicted directly
    Given an empty radix cache
    When I insert sequence "1,2,3" with block 10
    And I insert sequence "1,2,4" with block 11
    Then the cache holds 2 blocks
    When I evict one
    Then the cache holds 1 blocks
    And token 1 is a child of the root

  Scenario: evicting down to empty
    Given an empty radix cache
    When I insert sequence "1,1" with block 1
    And I insert sequence "2,2" with block 2
    And I evict one
    And I evict one
    Then evicting one returns false
    And the cache holds 0 blocks
