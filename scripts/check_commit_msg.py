import sys
import re

# expected format: #42 - add JWT refresh endpoint
COMMIT_MSG_PATTERN = re.compile(r"^#\d+ - .{10,}$")

def check_commit_message(msg: str) -> bool:
    # strip whitespace and newlines
    msg = msg.strip()

    # ignore merge commits
    if msg.startswith("Merge"):
        return True

    # ignore revert commits
    if msg.startswith("Revert"):
        return True

    return bool(COMMIT_MSG_PATTERN.match(msg))


def main() -> None:
    # pre-commit passes the commit message file path as an argument
    commit_msg_file = sys.argv[1]

    with open(commit_msg_file, "r") as f:
        commit_msg = f.read()

    if not check_commit_message(commit_msg):
        print(
            f"\nInvalid commit message format."
            f"\n\n   Got:      '{commit_msg.strip()}'"
            f"\n   Expected: '#<issue-number> - <description>'"
            f"\n   Example:  '#42 - add JWT refresh endpoint'"
            f"\n\n   Rules:"
            f"\n   - Must start with #<number>"
            f"\n   - Description must be at least 10 characters"
            f"\n   - Merge and Revert commits are exempt\n"
        )
        sys.exit(1)

    print(f"Commit message format valid.")
    sys.exit(0)


if __name__ == "__main__":
    main()