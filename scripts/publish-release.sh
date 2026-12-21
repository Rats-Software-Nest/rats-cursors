#!/usr/bin/env bash
# Completa um rascunho compatível e publica apenas após verificar os ativos remotos.
set -euo pipefail

packages=$1
notes=$2
tag=${RELEASE_TAG:?}
repo="repos/${GITHUB_REPOSITORY:?}"
commit=${GITHUB_SHA:?}
[[ ${GITHUB_REF:?} == refs/heads/main ]]
[[ "$tag" == "v$(cat VERSION)" ]]

verify_main() {
    local main
    main=$(git ls-remote --refs origin refs/heads/main | cut -f1)
    test "$main" = "$commit"
    test "$(git rev-parse HEAD)" = "$commit"
}

verify_tag() {
    git fetch --quiet --no-tags origin "refs/tags/$tag"
    test "$(git rev-parse 'FETCH_HEAD^{commit}')" = "$commit"
}

assets=(
    rats-original-charcoal.tar.gz
    rats-original-cream.tar.gz
    rats-original-charcoal-left.tar.gz
    rats-original-cream-left.tar.gz
    SHA256SUMS
)

verify_main
for name in "${assets[@]}"; do
    test -s "$packages/$name"
done

release=$(gh api --paginate --slurp "$repo/releases?per_page=100" |
    jq -c --arg tag "$tag" 'add | map(select(.tag_name == $tag)) | first // empty')
if [[ -z "$release" ]]; then
    if [[ -n "$(git ls-remote --refs origin "refs/tags/$tag")" ]]; then
        echo "A tag $tag já existe sem a release correspondente." >&2
        exit 1
    fi
    release=$(jq -n --arg tag "$tag" --arg commit "$commit" --rawfile body "$notes" \
        '{tag_name:$tag,target_commitish:$commit,name:$tag,body:$body,draft:true,prerelease:false}' |
        gh api --method POST "$repo/releases" --input -)
fi

if [[ "$(jq -r .draft <<< "$release")" == false ]]; then
    verify_tag
    echo "A release $tag já está publicada no commit $commit."
    exit 0
fi

test "$(jq -er .target_commitish <<< "$release")" = "$commit"
if [[ -n "$(git ls-remote --refs origin "refs/tags/$tag")" ]]; then
    verify_tag
fi
release_id=$(jq -er .id <<< "$release")
temp_dir=$(mktemp -d)
trap 'rm -rf -- "$temp_dir"' EXIT

for name in "${assets[@]}"; do
    asset=$(jq -c --arg name "$name" '.assets[] | select(.name == $name)' <<< "$release")
    if [[ -z "$asset" ]]; then
        asset=$(gh api --method POST "https://uploads.github.com/$repo/releases/$release_id/assets?name=$name" \
            -H 'Content-Type: application/octet-stream' --input "$packages/$name")
    fi
    asset_id=$(jq -er 'select(.state == "uploaded") | .id' <<< "$asset")
    gh api -H 'Accept: application/octet-stream' "$repo/releases/assets/$asset_id" > "$temp_dir/$name"
    cmp "$packages/$name" "$temp_dir/$name"
done

test "$(gh api "$repo/releases/$release_id" --jq '.assets | length')" -eq "${#assets[@]}"
verify_main
gh api --method PATCH "$repo/releases/$release_id" -F draft=false --jq .html_url
verify_tag
