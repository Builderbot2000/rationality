#!/usr/bin/env bash
# Checks that every .agda file has a plain-language companion (.md, same name)
# whose recorded SHA-256 matches the current .agda file.
# Exit status 1 if any companion is missing or out of date.
set -u
status=0
while IFS= read -r -d '' agda; do
  md="${agda%.agda}.md"
  name="$(basename "$agda")"
  if [ ! -f "$md" ]; then
    echo "MISSING   $md (no reading copy for $name)"; status=1; continue
  fi
  actual="$(sha256sum "$agda" | cut -c1-64)"
  recorded="$(grep -o 'SHA-256 `[0-9a-f]\{64\}`' "$md" | head -1 | grep -o '[0-9a-f]\{64\}')"
  if [ "$actual" != "$recorded" ]; then
    echo "STALE     $md (records ${recorded:-nothing}, $name is $actual)"; status=1
  else
    echo "OK        $md"
  fi
done < <(find . -name '*.agda' -not -path './_build/*' -not -path './.git/*' -print0)
exit $status
