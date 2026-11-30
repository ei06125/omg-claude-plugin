import json
import re

import yaml
from pytest_bdd import given, parsers, scenarios, then

scenarios("omg-teardown.feature")


def read_skill(repo_root, name):
    text = (repo_root / ".claude" / "skills" / name / "SKILL.md").read_text(
        encoding="utf-8"
    )
    _, front, body = text.split("---", 2)
    return {"front": yaml.safe_load(front), "body": re.sub(r"\s+", " ", body.strip())}


def assert_matches(pattern, skill):
    assert re.search(pattern, skill["body"], re.I), pattern


@given("the omg plugin manifest", target_fixture="manifest")
def given_manifest(repo_root):
    return json.loads(
        (repo_root / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
    )


@given(parsers.parse('the "{name}" skill'), target_fixture="skill")
def given_skill(repo_root, name):
    return read_skill(repo_root, name)


@then(parsers.parse('the "{name}" skill exists in that directory'))
def then_skill_exists(repo_root, manifest, name):
    assert (repo_root / manifest["skills"] / name / "SKILL.md").is_file()


@then("the model cannot invoke it on its own")
def then_not_model_invocable(skill):
    assert skill["front"].get("disable-model-invocation") is True


@then(parsers.parse('its front matter takes the "{argument}" argument'))
def then_takes_argument(skill, argument):
    assert argument in skill["front"].get("argument-hint", "")


@then(
    parsers.parse(
        'its instructions require saving every script created into a "{directory}" directory '
        "within its working directory"
    )
)
def then_saves_scripts(skill, directory):
    assert_matches(
        rf"for all scripts created, save them into a {re.escape(directory)} dir "
        r"within its corresponding working dir",
        skill,
    )


@then(
    parsers.parse('its instructions require saving a named session under "{directory}"')
)
def then_saves_named_summary(skill, directory):
    assert_matches(
        r"when `\$ARGUMENTS` is given, save the summary in "
        rf"`{re.escape(directory)}session-\$ARGUMENTS/`",
        skill,
    )


@then(
    "its instructions select the most recently modified session directory when unnamed"
)
def then_selects_latest_session(skill):
    assert_matches(
        r"otherwise, use the most recently modified direct `\.claude/session-\*/` directory",
        skill,
    )
    assert_matches(r"breaking ties by lexicographically greatest directory name", skill)


@then("its instructions create a UTC timestamped session directory if none exists")
def then_creates_first_session(skill):
    assert_matches(
        r"if none exists, create `\.claude/session-\$DATETIME/`.*current UTC time",
        skill,
    )


@then(
    parsers.parse(
        'its instructions require saving the summary into "{name}" within "{directory}", creating it if missing'
    )
)
def then_saves_diary_summary(skill, name, directory):
    assert_matches(
        rf"save the summary also to the {re.escape(name)} within {re.escape(directory)} dir "
        r"\(create if none\)",
        skill,
    )


@then(
    parsers.parse(
        'its instructions require saving cross-session information into "{name}"'
    )
)
def then_saves_cross_session(skill, name):
    assert_matches(
        rf"save cross-session information into the {re.escape(name)} as well", skill
    )


@then(
    "its instructions require saving important information unrelated to the workspace in long-term memory"
)
def then_saves_long_term(skill):
    assert_matches(
        r"save important information unrelated to workspace in long-term memory", skill
    )


@then(
    parsers.parse('its instructions keep the profile at "{path}" outside Git worktrees')
)
def then_saves_profile(skill, path):
    assert_matches(rf"save user profiling data .* into `{re.escape(path)}`", skill)
    assert_matches(r"resolved path is outside any git worktree before writing", skill)


@then(
    "its instructions omit sensitive content from the summary and notes before saving"
)
def then_omits_sensitive_content(skill):
    assert_matches(
        r"omit credentials, secrets, private paths, personal data, and production or customer "
        r"data from the conversation summary and cross-session notes before saving",
        skill,
    )


@then(
    "its instructions review the exact changes before staging and stop if they cannot be made safe"
)
def then_reviews_changes(skill):
    assert_matches(
        r"before staging, inspect the proposed paths and exact content changes",
        skill,
    )
    assert_matches(r"check scripts as well as summaries and notes", skill)
    assert_matches(r"redact sensitive content", skill)
    assert_matches(
        r"stop without committing if any proposed artifact cannot be made safe",
        skill,
    )


@then("its instructions leave pre-existing changes at destination paths untouched")
def then_preserves_destination_edits(skill):
    assert_matches(
        r"before writing.*check both the index and working tree for each destination",
        skill,
    )
    assert_matches(
        r"skip any destination with pre-existing staged, unstaged, or untracked changes",
        skill,
    )
    assert_matches(r"leave those files untouched", skill)


@then(
    "its instructions preserve unrelated staged changes by committing only reviewed paths"
)
def then_preserves_index(skill):
    assert_matches(r"stage only the reviewed files by explicit literal path", skill)
    assert_matches(
        r"working-tree content for them still matches the staged content",
        skill,
    )
    assert_matches(r"stop if the paths or content differ from what was reviewed", skill)
    assert_matches(
        r"git --literal-pathspecs commit --only .* -- <reviewed paths>",
        skill,
    )
    assert_matches(r"preserve unrelated staged changes", skill)


@then(
    "its instructions exclude the profile, ignored files, and paths outside the worktree"
)
def then_excludes_ineligible_paths(skill):
    assert_matches(r"only changed files written by this teardown", skill)
    assert_matches(
        r"exclude `PEDRO\.md`, git-ignored files .* and paths outside the worktree",
        skill,
    )


@then("its instructions skip the commit when no eligible changes remain")
def then_skips_empty_commit(skill):
    assert_matches(r"skip the commit if no eligible changes remain", skill)


@then("its instructions keep hooks enabled and neither amend nor push")
def then_keeps_commit_safeguards(skill):
    assert_matches(
        r"create a new commit with hooks enabled, never amend, and do not push",
        skill,
    )


@then(parsers.parse('its instructions use the "{placeholder}" placeholder'))
def then_uses_placeholder(skill, placeholder):
    assert placeholder in skill["body"]


@then(parsers.parse('its instructions contain no "{template}" template'))
def then_no_template(skill, template):
    assert template not in skill["body"]
