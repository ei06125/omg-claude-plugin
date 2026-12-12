Feature: omg-teardown
  As the owner of the omg plugin
  I want to run /omg:teardown at the end of a session
  So that its scripts, summary and cross-session facts are saved for the next session without me collecting them by hand

  Scenario: The plugin ships the teardown skill
    Given the omg plugin manifest
    Then the "teardown" skill exists in that directory

  Scenario: The teardown skill runs only when invoked explicitly
    Given the "teardown" skill
    Then the model cannot invoke it on its own

  Scenario: The skill accepts an optional session name
    Given the "teardown" skill
    Then its front matter takes the "session-name" argument

  Scenario: The skill saves the scripts it created
    Given the "teardown" skill
    Then its instructions require saving every script created into a "scripts/" directory within its working directory

  Scenario: The skill saves the summary into the session directory
    Given the "teardown" skill
    Then its instructions require saving a named session under ".claude/"
    And its instructions select the most recently modified session directory when unnamed

  Scenario: The first unnamed session gets a timestamped directory
    Given the "teardown" skill
    Then its instructions create a UTC timestamped session directory if none exists

  Scenario: The skill saves the summary and cross-session information into the diary
    Given the "teardown" skill
    Then its instructions require saving the summary into "DIARY.md" within ".claude/", creating it if missing
    And its instructions require saving cross-session information into "DIARY.md"

  Scenario: The skill saves information unrelated to the workspace in long-term memory
    Given the "teardown" skill
    Then its instructions require saving important information unrelated to the workspace in long-term memory

  Scenario: The skill saves user profiling data
    Given the "teardown" skill
    Then its instructions keep the profile at "~/.claude/PEDRO.md" outside Git worktrees

  Scenario: Sensitive content stays out of session memory and commits
    Given the "teardown" skill
    Then its instructions omit sensitive content from the summary and notes before saving
    And its instructions review the exact changes before staging and stop if they cannot be made safe

  Scenario: The commit preserves existing user changes
    Given the "teardown" skill
    Then its instructions leave pre-existing changes at destination paths untouched
    And its instructions preserve unrelated staged changes by committing only reviewed paths

  Scenario: A teardown commit contains only eligible changes
    Given the "teardown" skill
    Then its instructions exclude the profile, ignored files, and paths outside the worktree
    And its instructions skip the commit when no eligible changes remain
    And its instructions keep hooks enabled and neither amend nor push

  Scenario: The skill uses the real argument placeholder
    Given the "teardown" skill
    Then its instructions use the "$ARGUMENTS" placeholder
    And its instructions contain no "{{ARGUMENT}}" template
