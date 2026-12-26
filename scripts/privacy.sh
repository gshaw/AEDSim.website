#!/usr/bin/env bash
# Prints the privacy page: the AEDSim repo's policy on main. The app's policy is the only
# copy to edit. It becomes a web page with three changes: front matter in place of its
# title and its note to maintainers, plain text for a link into the app's repo, which is
# private, and an email address in place of a pointer back to this site.
set -euo pipefail
cd "$(dirname "$0")/.."
app=${AEDSIM_REPO:-$HOME/Developer/AEDSim}
email=$(sed -nE 's/^email = "(.*)"$/\1/p' hugo.toml)
policy=$(git -C "$app" show origin/main:Docs/privacy-policy.md)

fail() {
  echo "Docs/privacy-policy.md changed shape: $1" >&2
  exit 1
}
[[ $(head -1 <<<"$policy") == "# Privacy policy" ]] || fail "its first line"
grep -q '^_This is the shipped policy' <<<"$policy" || fail "the note to maintainers"
grep -q '^Questions: <https://aedsim.com>' <<<"$policy" || fail "the Questions line"
updated=$(sed -nE 's/^_Last updated: ([0-9-]+)\._$/\1/p' <<<"$policy")
[[ -n $updated ]] || fail "the Last updated line"

page=$(
  tail -n +2 <<<"$policy" |
    awk '/^_This is the shipped policy/ { skip = 1 } skip { if (/_$/) { skip = 0; getline }; next } { print }' |
    sed -E -e 's/\[([^]]+)\]\(\.\.\/[^)]*\)/\1/g' \
      -e "s|^Questions: .*|Questions: [$email](mailto:$email), or Email Developer in the app’s Settings.|"
)
! grep -q '](\.\./' <<<"$page" || fail "a link into the repo is left"
printf -- '---\ntitle: AED Sim Privacy Policy\ndescription: AED Sim collects nothing. No account, no ads, no tracking.\nupdated: %s\n---\n' "$updated"
printf '%s\n' "$page"
